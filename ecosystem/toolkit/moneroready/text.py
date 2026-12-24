"""Reveal invisible characters in a file, or remove them.

People cannot see these characters, but a language model reads them. Use "-" to
read standard input. With --clean the text is printed without them.
"""
import sys

from .repo import add_output_options, check_hidden, clean, finding, is_hidden, report


def tag_message(text):
    """Decode ASCII smuggled in Unicode tag characters."""
    return "".join(chr(ord(c) - 0xE0000) for c in text if 0xE0020 <= ord(c) <= 0xE007E)


def scan(text, name="input"):
    lines = text.split("\n")
    for number, level, kind, message in check_hidden(text):
        secret = tag_message(lines[number - 1])
        if secret:
            message += f", it says: {clean(secret)}"
        yield finding(level, kind, name, message, number)


def add_arguments(parser):
    parser.add_argument("file", help='file to check, or "-" for standard input')
    parser.add_argument("--clean", action="store_true", help="print the text without hidden characters")
    add_output_options(parser)


def run(args):
    try:
        if args.file == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(args.file, "rb") as handle:
                data = handle.read()
    except OSError as error:
        print(f"Could not read the file: {clean(error.strerror or str(error))}", file=sys.stderr)
        return 2
    text = data.decode("utf-8", errors="replace")
    if args.clean:
        flagged = {number for number, *_ in check_hidden(text)}
        lines = ["".join(c for c in line if not is_hidden(c)) if number in flagged else line
                 for number, line in enumerate(text.split("\n"), 1)]
        sys.stdout.buffer.write("\n".join(lines).encode("utf-8"))
        return 0
    name = "stdin" if args.file == "-" else args.file
    return report(list(scan(text, name)), args, "Emoji and right-to-left languages can use such characters too.")
