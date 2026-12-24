import argparse
import sys

from . import __version__, agent, history, kev, page, repo, skill, text, trial

COMMANDS = {
    "repo": (repo, "find configs that can auto-run code or steer an AI agent"),
    "skill": (skill, "check an AI agent skill before you install it"),
    "history": (history, "find commits with copied or misleading dates"),
    "text": (text, "reveal invisible characters in a file"),
    "page": (page, "list third-party scripts on a payment page"),
    "kev": (kev, "match your products against CISA's exploited vulnerabilities"),
    "agent": (agent, "review what your own AI agents are allowed to do"),
    "trial": (trial, "test whether your own AI agent falls for hidden instructions"),
}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="moneroready", description="Defensive checks for people "
                                     "who work with AI agents.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    for name, (module, summary) in COMMANDS.items():
        sub = commands.add_parser(name, help=summary, description=module.__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
        module.add_arguments(sub)
    args = parser.parse_args(argv)
    try:
        return COMMANDS[args.command][0].run(args)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
