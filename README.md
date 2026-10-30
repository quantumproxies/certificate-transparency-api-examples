# Subdomain Finder

[![ci](https://github.com/quantumproxies/subdomain-finder/actions/workflows/ci.yml/badge.svg)](https://github.com/quantumproxies/subdomain-finder/actions/workflows/ci.yml) ![python](https://img.shields.io/badge/python-3.9%2B-blue) ![license](https://img.shields.io/badge/license-MIT-green) ![dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

Find the subdomains of a domain from Python or the command line. Subdomain Finder reads Certificate Transparency logs, the public logs where certificate authorities record the TLS certificates they issue, and returns each hostname with how many certificates name it, when it was first and last seen and which authorities issued for it; or one row per certificate, with its DNS names, issuer and validity dates. It is passive: nothing is sent to the domain itself, and there is no wordlist or resolver to maintain. The code is free and open source (MIT) and runs on the QuanticData Data API: sign in once and run a domain.

```bash
pip install git+https://github.com/quantumproxies/subdomain-finder
subdomain-finder login
subdomain-finder subdomains quanticdata.io --output-field subdomains -o subdomains.csv
```

`login` opens the QuanticData sign-in page in your browser. New accounts get $2 of free usage every month, no card required: [create one](https://app.quanticdata.io/register?utm_source=github&utm_medium=readme&utm_campaign=subdomain-finder).

## What it scrapes

| Command | Input | Returns | Per run |
|---|---|---|---|
| `subdomain-finder subdomains` | domain | Hostname, certificate count, first and last seen, issuers; or one row per certificate, 18 fields per row ([fields and price](https://quanticdata.io/collectors/certificate-transparency-api/?utm_source=github&utm_medium=readme&utm_campaign=subdomain-finder)) | up to 500 |

`--output-field subdomains` turns the certificates into a hostname list; leave it out for one row per certificate (`dns_names`, `issuer`, `not_before`, `not_after`, `revoked`, `expired`, `wildcard`, `validity_days`, `pubkey_sha256`). `--no-include-subdomains` keeps only the certificates issued for the domain name itself.

## Sample output

A real row from `subdomain-finder subdomains quanticdata.io --output-field subdomains --max-results 3` (2026-10-23):

```json
{
  "rank": 1,
  "domain": "quanticdata.io",
  "issuers": [
    "Google Trust Services",
    "Let's Encrypt"
  ],
  "last_seen": "2026-09-24T07:27:22Z",
  "subdomain": "*.quanticdata.io",
  "first_seen": "2026-07-25T22:36:09Z",
  "certificates": 4
}
```

## Python

```python
from quanticdata_subdomain_finder import SubdomainFinder

finder = SubdomainFinder()  # saved login, or QUANTICDATA_API_KEY

hosts = finder.subdomains("quanticdata.io", output_field="subdomains", max_results=500)
for h in hosts:
    print(h["subdomain"], h["certificates"], h["first_seen"], h["last_seen"], h["issuers"])
hosts.to_csv("quanticdata_subdomains.csv")

certs = finder.subdomains("quanticdata.io", max_results=100)
for c in certs:
    print(c["not_after"], c["issuer"], c["expired"], c["dns_names"])
```

Each call returns a `Run`: iterate it for the rows (plain dicts), take `len()`, or save it with `to_csv()`, `to_json()`, `to_jsonl()` or `to_dataframe()` (pandas). Errors are specific: `InsufficientCredit`, `RateLimited`, `InvalidInput`, `JobFailed`, `AuthError`.

## Examples

- **New subdomain alerts**: Keep the known hostnames of your domains in a file and print, then record, every hostname that shows up in the logs since the last run. See [`examples/new_subdomains.py`](examples/new_subdomains.py).
- **Subdomain inventory**: Run a list of domains and get one CSV with every hostname, how many certificates name it and when it was first and last seen. See [`examples/subdomains_to_csv.py`](examples/subdomains_to_csv.py).
- **Certificate expiry check**: List the certificates of a domain that are still valid but expire within the next days, with their names and issuer. See [`examples/expiring_certificates.py`](examples/expiring_certificates.py).

## Command line

Results print as a table; `-o file.csv`, `-o file.json` or `-o file.jsonl` writes a file. List inputs take `a b c`, `a,b,c`, `@file.txt` (one per line) or `-` (stdin). `--no-wait` starts a long run in the background and prints its id; `subdomain-finder run <id> -o out.csv` collects it later.

### `subdomain-finder subdomains`

Hostnames and certificates of a domain from Certificate Transparency logs. With --output-field subdomains you get one row per distinct hostname, with how many certificates name it, first and last seen and the issuing authorities; the default, certificates, gives one row per certificate with its DNS names, issuer and validity.

```
subdomain-finder subdomains DOMAIN [options]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `DOMAIN` | string |  | Bare domain, e.g. quanticdata.io. |
| `--output-field` | certificates / subdomains | `subdomains` | subdomains: one row per distinct hostname. certificates (the default): one row per certificate. |
| `--include-subdomains` | boolean | `True` | Also read the certificates issued for names under the domain, wildcards included (default on). |
| `--max-results` | integer | `50` | How many records to deliver at most (1–500). You pay only for delivered records. |

## Output fields

<details><summary><code>subdomain-finder subdomains</code>: 18 fields</summary>

| Field | Type | Description |
|---|---|---|
| `rank` | integer | 1-based position. |
| `subdomain` | string or null | Hostname, as named on the certificates; wildcard names such as *.example.com included (subdomains). |
| `domain` | string or null | The queried domain (output=subdomains). |
| `id` | string or null | Certificate issuance id (certificates). |
| `dns_names` | string[] | DNS names on the certificate (output=certificates). |
| `issuer` | string or null | Issuing CA (output=certificates). |
| `not_before` | string or null | Validity start (output=certificates). |
| `not_after` | string or null | Validity end (output=certificates). |
| `revoked` | boolean or null | Revocation flag (output=certificates). |
| `issuer_dn` | string or null | Issuer distinguished name (certificates). |
| `validity_days` | integer or null | Validity window in days (certificates). |
| `expired` | boolean or null | Whether the certificate has expired (certificates). |
| `wildcard` | boolean or null | Whether it covers a wildcard name (certificates). |
| `pubkey_sha256` | string or null | SHA-256 of the public key (certificates). |
| `certificates` | integer or null | How many certificates name this hostname (subdomains). |
| `first_seen` | string or null | Earliest certificate for this hostname (subdomains). |
| `last_seen` | string or null | Latest certificate for this hostname (subdomains). |
| `issuers` | string[] or null | Certificate authorities that issued for this hostname (subdomains). |

</details>

## Sign-in and API keys

- `subdomain-finder login` signs you in with OAuth 2.1 and PKCE in the browser. The token is stored in `~/.config/quanticdata/credentials.json` (readable only by you) and refreshed automatically. One login serves every QuanticData tool on the machine.
- No browser on the machine (SSH, Docker, Colab): run `subdomain-finder login --no-browser`, open the link anywhere, then paste back the address the browser ends on.
- Scripts and CI: set `QUANTICDATA_API_KEY` to a key from the dashboard, or store one with `subdomain-finder login --api-key`.
- `subdomain-finder logout` revokes the token. The connection is listed under API keys in the dashboard as "API · QuanticData CLI"; deleting that key disconnects every machine that uses it.

## Pricing

The code is free and MIT-licensed. Runs are billed to your QuanticData account per delivered row, at the price shown on each collector page linked above; $2 of usage is free every month and failed runs are never billed. Plans with higher limits: [pricing](https://quanticdata.io/pricing/?utm_source=github&utm_medium=readme&utm_campaign=subdomain-finder).

## Other ways to call it

The same data over plain HTTP:

```bash
curl -X POST https://api.quanticdata.io/v1/scraper/collectors/certificate_transparency/run \
  -H "Authorization: Bearer $QUANTICDATA_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"input": {"domain": "quanticdata.io", "output": "subdomains", "max_results": 3}}'
```

- [API reference](https://quanticdata.io/docs/?utm_source=github&utm_medium=readme&utm_campaign=subdomain-finder) with Python, Node, PHP and curl examples.
- [MCP server](https://quanticdata.io/mcp-server/?utm_source=github&utm_medium=readme&utm_campaign=subdomain-finder) to give Claude, Cursor or any MCP client the same tools.
- [n8n node](https://github.com/quantumproxies/n8n-nodes-quanticdata) for no-code workflows.

## FAQ

**Is this subdomain finder free?**

The code is free and MIT-licensed. Lookups run on your QuanticData account: $2 of usage is free every month with no card, then you pay per delivered row at the price shown on the collector page. Failed runs are never billed.

**Do I need proxies, a wordlist or a local tool?**

No. It reads Certificate Transparency logs, so it sends nothing to the target domain and needs no wordlist, resolver or brute force. You send a domain and get rows back; the lookups run on QuanticData's side.

**Which subdomains does it find?**

Every hostname named on a TLS certificate logged for the domain or for the names under it, wildcard names such as *.example.com included, with the dates and authorities of those certificates.

**How many subdomains can one run return?**

Up to 500 rows per run, 50 by default: raise it with --max-results and you pay only for what is delivered.

**Can I export to CSV?**

Add -o subdomains.csv (or .json, .jsonl). Lists such as the issuers and the DNS names of a certificate are joined with '; ', so the file opens cleanly in Excel or Google Sheets.

**Can I run it on a schedule?**

Yes. Set QUANTICDATA_API_KEY in the environment and call the CLI or examples/new_subdomains.py from cron, GitHub Actions or any scheduler to catch new hostnames as their certificates are logged.

## Related scrapers

- [WHOIS API](https://github.com/quantumproxies/whois-api): WHOIS API and DNS lookup API for Python and the command line.
- [Wayback Machine Scraper](https://github.com/quantumproxies/wayback-machine-scraper): Wayback Machine scraper for Python and the command line.
- [Web Scraper API](https://github.com/quantumproxies/web-scraper-api): Web scraper API for Python and the command line.

## License

MIT. Built and maintained by [QuanticData](https://quanticdata.io/?utm_source=github&utm_medium=readme&utm_campaign=subdomain-finder).
