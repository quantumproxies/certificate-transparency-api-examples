"""Report hostnames that appeared in Certificate Transparency logs since the last run.

    python new_subdomains.py quanticdata.io quantumproxies.io --known known_hosts.txt

known_hosts.txt keeps every hostname seen so far, one per line. Each run prints
the new ones with the date of their first certificate and adds them to the
file; the first run only fills it. Run it daily from cron to be told when a
certificate is issued for a name you did not know about.
"""

import argparse
import os

from quanticdata_subdomain_finder import SubdomainFinder


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("domains", nargs="+")
    parser.add_argument("--known", default="known_hosts.txt", help="file with the hostnames seen so far")
    parser.add_argument("--max", type=int, default=500, help="hostnames per domain (max 500)")
    args = parser.parse_args()

    first_run = not os.path.exists(args.known)
    known = set()
    if not first_run:
        with open(args.known, encoding="utf-8") as fh:
            known = {line.strip() for line in fh if line.strip()}

    finder = SubdomainFinder()
    new = []
    for domain in args.domains:
        run = finder.subdomains(domain, output_field="subdomains", max_results=args.max)
        for row in run:
            host = row.get("subdomain")
            if host and host not in known:
                known.add(host)
                new.append(row)
        print(f"{domain}: {len(run)} hostnames in the logs")

    if first_run:
        print(f"{len(new)} hostnames saved to {args.known}; the next runs report only new ones")
    else:
        for row in new:
            issuers = ", ".join(row.get("issuers") or [])
            print(f"new: {row['subdomain']}  first certificate {row.get('first_seen')}  issued by {issuers}")
        print(f"{len(new)} new hostnames")
    with open(args.known, "a", encoding="utf-8") as fh:
        for row in new:
            fh.write(row["subdomain"] + "\n")


if __name__ == "__main__":
    main()
