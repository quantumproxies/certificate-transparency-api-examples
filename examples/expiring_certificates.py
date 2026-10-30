"""Certificates of a domain that are still valid but expire soon.

    python expiring_certificates.py quanticdata.io --days 30

Reads one row per certificate (the default output), keeps those that are not
expired or revoked and end within --days, and writes them to
expiring_certificates.csv, soonest first.
"""

import argparse
from datetime import datetime, timedelta, timezone
from typing import Optional

from quanticdata_subdomain_finder import SubdomainFinder, write


def parse_time(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("domain")
    parser.add_argument("--days", type=int, default=30, help="report certificates ending within this many days")
    parser.add_argument("--max", type=int, default=500, help="certificates to read (max 500)")
    parser.add_argument("--out", default="expiring_certificates.csv")
    args = parser.parse_args()

    now = datetime.now(timezone.utc)
    limit = now + timedelta(days=args.days)
    finder = SubdomainFinder()
    run = finder.subdomains(args.domain, max_results=args.max)

    soon = []
    for cert in run:
        ends = parse_time(cert.get("not_after"))
        if ends is None or cert.get("expired") or cert.get("revoked") or not now <= ends <= limit:
            continue
        soon.append({"days_left": (ends - now).days, **cert})
    soon.sort(key=lambda c: c["days_left"])

    for cert in soon:
        print(f"{cert['days_left']:4} days  {cert.get('issuer')}  {', '.join(cert.get('dns_names') or [])}")
    write(soon, args.out)
    print(f"{len(soon)} of {len(run)} certificates end within {args.days} days; written to {args.out}")


if __name__ == "__main__":
    main()
