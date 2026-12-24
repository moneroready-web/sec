"""Match your products against CISA's Known Exploited Vulnerabilities catalog.

Examples:
  moneroready kev "cisco asa" fortiweb veeam
  moneroready kev --products products.txt --days 90
  moneroready kev --days 7            everything added in the last week
"""
import json
import sys
from datetime import date, timedelta

from . import net
from .repo import HIGH, MEDIUM, add_output_options, clean, finding, report

FEED = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"


def matches(entry, terms):
    text = " ".join(str(entry.get(k, "")) for k in ("vendorProject", "product", "vulnerabilityName")).lower()
    return not terms or any(all(word in text for word in term.lower().split()) for term in terms)


def scan(catalog, terms, days, today=None):
    today = today or date.today()
    since = today - timedelta(days=days) if days else date.min
    for entry in catalog["vulnerabilities"]:
        if date.fromisoformat(entry["dateAdded"]) < since or not matches(entry, terms):
            continue
        due = entry.get("dueDate") or ""
        overdue = bool(due) and date.fromisoformat(due) < today
        ransomware = str(entry.get("knownRansomwareCampaignUse", "")).lower() == "known"
        notes = [f"added {entry['dateAdded']}"]
        if due:
            notes.append(f"US agency deadline {due}" + (" (passed)" if overdue else ""))
        if ransomware:
            notes.append("used by ransomware")
        name = f"{entry.get('vendorProject', '')} {entry.get('product', '')}".strip()
        yield finding(HIGH if overdue or ransomware else MEDIUM, "exploited-vulnerability",
                      clean(entry["cveID"], 40),
                      f"{clean(name, 80)}: {clean(entry.get('vulnerabilityName', ''))}; {', '.join(notes)}")


def read_products(path):
    with open(path, encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip() and not line.startswith("#")]


def add_arguments(parser):
    parser.add_argument("product", nargs="*", help='for example "cisco asa" or fortiweb')
    parser.add_argument("--products", metavar="FILE", help="file with one product per line")
    parser.add_argument("--days", type=int, default=30,
                        help="how far back to look, 0 for the whole catalog (default: 30)")
    parser.add_argument("--file", help="use a downloaded copy of the catalog")
    add_output_options(parser)


def run(args):
    try:
        terms = args.product + (read_products(args.products) if args.products else [])
        if args.products and not terms:
            print("The product list is empty", file=sys.stderr)
            return 2
        if args.file:
            with open(args.file, encoding="utf-8") as handle:
                catalog = json.load(handle)
        else:
            catalog = json.loads(net.get(FEED)[2])
        found = list(scan(catalog, terms, args.days))
    except (OSError, net.FetchError) as error:
        print(f"Could not load the data: {clean(str(error))}", file=sys.stderr)
        return 2
    except (ValueError, KeyError, TypeError, OverflowError):
        print("The catalog has an unexpected format", file=sys.stderr)
        return 2
    return report(found, args, "A match means the product is on the list, not that your version is affected.")
