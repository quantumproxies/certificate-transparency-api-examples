"""Subdomains of a list of domains, in one CSV.

    python subdomains_to_csv.py quanticdata.io quantumproxies.io --out subdomains.csv

One row per hostname with the domain it belongs to, how many certificates name
it, when it was first and last seen and the issuing authorities.
"""

import argparse

from quanticdata_subdomain_finder import SubdomainFinder, write


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("domains", nargs="+")
    parser.add_argument("--max", type=int, default=500, help="hostnames per domain (max 500)")
    parser.add_argument("--out", default="subdomains.csv")
    args = parser.parse_args()

    finder = SubdomainFinder()
    rows = []
    for domain in args.domains:
        run = finder.subdomains(domain, output_field="subdomains", max_results=args.max)
        wildcards = sum(1 for r in run if (r.get("subdomain") or "").startswith("*."))
        print(f"{domain}: {len(run)} hostnames, {wildcards} of them wildcard names")
        rows.extend(run)

    write(rows, args.out)
    print(f"{len(rows)} rows written to {args.out}")


if __name__ == "__main__":
    main()
