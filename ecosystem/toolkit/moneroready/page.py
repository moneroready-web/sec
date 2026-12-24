"""List the scripts from other companies on a web page.

Card skimmers often arrive through a third-party script on the checkout page.
Give the address of your page or a saved HTML file. Only the HTML is read: scripts
that are added later by other scripts are not visible here.
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

from . import net
from .repo import HIGH, INFO, MEDIUM, add_output_options, clean, finding, report

CARD = re.compile(r"card.?(?:number|no\b|num)|cc-?(?:number|num|csc|exp)|\bcvv\b|\bcvc\b|securitycode", re.I)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.base, self.scripts, self.frames, self.card, self.csp = None, [], [], False, None

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        line = self.getpos()[0]
        if tag == "base" and self.base is None and a.get("href"):
            self.base = a["href"]
        elif tag == "script" and a.get("src"):
            self.scripts.append((a["src"], bool(a.get("integrity")), line))
        elif tag == "iframe" and a.get("src"):
            self.frames.append((a["src"], line))
        elif tag == "input" and CARD.search(" ".join(
                a.get(k, "") for k in ("autocomplete", "name", "id", "placeholder"))):
            self.card = True
        elif tag == "meta" and a.get("http-equiv", "").lower() == "content-security-policy":
            self.csp = a.get("content", "")


def own_host(host, page_host):
    root = page_host.removeprefix("www.")
    return host == root or host.endswith("." + root)


def check_policy(csp):
    rules = {}
    for part in csp.split(";"):
        words = part.split()
        if words:
            rules.setdefault(words[0].lower(), [w.lower() for w in words[1:]])
    sources = rules.get("script-src", rules.get("default-src"))
    if sources is None:
        return "the content security policy does not limit scripts"
    if {"*", "http:", "https:"} & set(sources) and "'strict-dynamic'" not in sources:
        return "the content security policy allows scripts from any site"
    if "'unsafe-inline'" in sources and not any(s.startswith(("'nonce-", "'sha")) for s in sources):
        return "the content security policy allows any inline script"
    return None


def scan(html, url, csp=None, check_csp=True):
    page = Page()
    page.feed(html)
    base = urljoin(url, page.base) if page.base else url
    host = urlsplit(url).hostname or ""
    name = url or "page"
    if page.card:
        yield finding(INFO, "card-fields", name, "the page has card fields of its own")
    for src, pinned, line in page.scripts:
        full = urljoin(base, src.strip())
        other = urlsplit(full).hostname
        if not other or (host and own_host(other, host)):
            continue
        if pinned:
            yield finding(INFO, "third-party-script", name, f"pinned with a checksum: {clean(full)}", line)
        else:
            yield finding(HIGH if page.card else MEDIUM, "third-party-script", name,
                          f"{clean(other, 80)} can change this script at any time: {clean(full)}", line)
    for src, line in page.frames:
        other = urlsplit(urljoin(base, src.strip())).hostname
        if other and not (host and own_host(other, host)):
            yield finding(INFO, "third-party-frame", name, f"frame from {clean(other, 80)}", line)
    if check_csp:
        policies = [p for p in (csp, page.csp) if p]
        problems = [check_policy(p) for p in policies]
        if not policies:
            yield finding(MEDIUM, "no-script-policy", name, "no content security policy")
        elif all(problems):
            yield finding(MEDIUM, "weak-script-policy", name, problems[0])


def add_arguments(parser):
    parser.add_argument("target", help="address of your page, or a saved HTML file")
    parser.add_argument("--site", default="", help="for a saved file: the address it was saved from")
    add_output_options(parser)


def run(args):
    try:
        if re.match(r"https?://", args.target, re.I):
            url, headers, body = net.get(args.target)
            csp = ", ".join(headers.get_all("Content-Security-Policy") or [])
            charset = headers.get_content_charset() or "utf-8"
            try:
                html = body.decode(charset, "replace")
            except LookupError:
                html = body.decode("utf-8", "replace")
            found = list(scan(html, url, csp))
        elif os.path.isfile(args.target):
            with open(args.target, encoding="utf-8", errors="replace") as handle:
                found = list(scan(handle.read(), args.site, check_csp=False))
        else:
            print(f"Not a web address or a file: {clean(args.target)}", file=sys.stderr)
            return 2
    except (net.FetchError, OSError, ValueError) as error:
        print(f"Could not read the page: {clean(str(error))}", file=sys.stderr)
        return 2
    return report(found, args, "Scripts loaded by other scripts are not shown.")
