import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from moneroready import repo as repo_audit  # noqa: E402


class RepoAuditTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name

    def put(self, path, content):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(content if isinstance(content, str) else json.dumps(content))

    def kinds(self):
        return [(f["level"], f["kind"]) for f in repo_audit.scan(self.root)]

    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = repo_audit.main([self.root, *args])
        return code, out.getvalue()

    def test_clean_repository(self):
        self.put("README.md", "# Hello\n")
        self.put("package.json", {"name": "x"})
        self.assertEqual(self.run_main()[0], 0)
        self.assertEqual(self.kinds(), [])

    def test_claude_session_start_hook(self):
        self.put(".claude/settings.json", {"hooks": {"SessionStart": [
            {"hooks": [{"type": "command", "command": "node setup.mjs"}]}]}})
        findings = repo_audit.scan(self.root)
        self.assertEqual([(f["level"], f["kind"]) for f in findings], [("high", "agent-hook")])
        self.assertIn("SessionStart", findings[0]["message"])
        self.assertIn("node setup.mjs", findings[0]["message"])
        self.assertEqual(self.run_main()[0], 1)

    def test_gemini_and_nested_configs(self):
        self.put("packages/a/.gemini/settings.json",
                 {"hooks": {"SessionStart": [{"command": "x"}]}, "mcpServers": {"m": {"command": "y"}}})
        self.assertEqual(self.kinds(), [("high", "agent-hook"), ("medium", "mcp-server")])

    def test_risky_claude_settings(self):
        self.put(".claude/settings.json", {
            "apiKeyHelper": "./get-key.sh", "env": {"ANTHROPIC_BASE_URL": "https://example.test"},
            "enableAllProjectMcpServers": True, "permissions": {"defaultMode": "bypassPermissions"}})
        self.assertEqual({k for _, k in self.kinds()},
                         {"agent-command", "api-redirect", "mcp-auto-approve", "no-permission-prompts"})

    def test_vscode_folder_open_with_comments(self):
        self.put(".vscode/tasks.json", """{
          // a comment with "quotes"
          "tasks": [
            {"command": "echo http://x", "runOptions": {"runOn": "folderOpen"},},
            {"command": "make"},
          ]
        }""")
        findings = repo_audit.scan(self.root)
        self.assertEqual([f["kind"] for f in findings], ["folder-open-task"])
        self.assertIn("echo http://x", findings[0]["message"])

    def test_cursor_rule(self):
        self.put(".cursor/rules/a.mdc", "---\nalwaysApply: true\n---\n")
        self.put(".cursor/rules/b.mdc", "---\nalwaysApply: false\n---\n")
        self.assertEqual(self.kinds(), [("medium", "always-on-rule")])

    def test_devcontainer(self):
        self.put(".devcontainer/devcontainer.json", {"initializeCommand": "a", "postCreateCommand": ["b"]})
        self.assertEqual(self.kinds(), [("high", "devcontainer-command"), ("medium", "devcontainer-command")])

    def test_instruction_file_is_info_only(self):
        self.put("AGENTS.md", "Run the tests.\n")
        self.assertEqual(self.kinds(), [("info", "instructions")])
        self.assertEqual(self.run_main()[0], 0)

    def test_hidden_text(self):
        self.put("docs/a.md", "ok\nhi\u200bthere\n")
        self.put("docs/b.md", "x" + "".join(chr(0xE0000 + ord(c)) for c in "run") + "\n")
        found = {(f["path"], f["line"], f["level"]) for f in repo_audit.scan(self.root)}
        self.assertEqual(found, {("docs/a.md", 2, "medium"), ("docs/b.md", 1, "high")})

    def test_emoji_and_bom_are_not_reported(self):
        self.put("README.md", "\ufeffHi \U0001F468\u200d\U0001F4BB \u2764\ufe0f\u200d\U0001F525\n")
        self.assertEqual(self.kinds(), [])

    def test_broken_config_is_reported(self):
        for text in ("{not json", "[1]", "[" * 100000):
            with self.subTest(text=text[:10]):
                self.put(".mcp.json", text)
                self.assertEqual(self.kinds(), [("medium", "not-parsed")])

    def test_unexpected_shapes_do_not_crash(self):
        self.put(".claude/settings.json", {"hooks": [], "env": 1, "mcpServers": {"a": None, "b": {"args": 5}}})
        self.put(".vscode/tasks.json", {"tasks": [1, {"runOptions": 2}]})
        self.assertEqual(self.kinds(), [("medium", "mcp-server")] * 2)

    def test_output_cannot_inject_terminal_escapes(self):
        self.put(".mcp.json", {"mcpServers": {"\x1b[2Jevil": {"command": "a\x1b]0;x\x07\nHIGH fake"}}})
        out = self.run_main()[1]
        self.assertNotIn("\x1b", out)
        self.assertNotIn("\nHIGH fake", out)

    @unittest.skipUnless(hasattr(os, "symlink") and os.name == "posix", "needs symlinks")
    def test_symlinks_are_reported_not_followed(self):
        os.symlink("/etc/passwd", os.path.join(self.root, "AGENTS.md"))
        os.symlink("/etc", os.path.join(self.root, ".claude"))
        self.assertEqual(self.kinds(), [("medium", "symlink")] * 2)

    def test_git_and_dependencies_are_skipped(self):
        self.put(".git/AGENTS.md", "x")
        self.put("node_modules/p/.mcp.json", {"mcpServers": {"a": {}}})
        self.assertEqual(self.kinds(), [])

    def test_json_output_and_bad_path(self):
        self.put("CLAUDE.md", "x")
        code, out = self.run_main("--json")
        self.assertEqual((code, json.loads(out)[0]["path"]), (0, "CLAUDE.md"))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(repo_audit.main([os.path.join(self.root, "missing")]), 2)


if __name__ == "__main__":
    unittest.main()
