# Certificate Transparency (subdomains) API — examples

Subdomains and issued certificates for a domain, from CT logs — the OSINT subdomain finder.

**Live page, full schema & pricing → [quanticdata.io/collectors/certificate-transparency-api/](https://quanticdata.io/collectors/certificate-transparency-api/)**

Enumerates a domain's subdomains and TLS certificates from Certificate Transparency logs (via certspotter, not the flaky crt.sh). Because every publicly-trusted certificate is logged, CT is the canonical way to discover subdomains without brute force. Output 'subdomains' returns the distinct hostnames; 'certificates' returns one row per cert with its DNS names, issuer and validity window.

## Quick start (curl)

```bash
curl -X POST https://api.quanticdata.io/v1/scraper/collectors/certificate_transparency/run \
  -H "Authorization: Bearer $QD_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "github.com", "output": "subdomains", "max_results": 100}'
```

## Python

See [`example.py`](example.py):

```bash
export QD_API_KEY=qd_live_...   # https://quanticdata.io/
python3 example.py
```

## Inputs

- `domain` (string, required) — Bare domain, e.g. example.com.
- `output` (string) — 'subdomains' (distinct hostnames) or 'certificates' (one row per cert).
- `include_subdomains` (boolean) — Include certs covering *.domain (the point of a subdomain scan).
- `max_results` (integer) — How many records to deliver at most (1–500). You pay only for delivered records.

## Output — one row per record

| field | type | description |
|---|---|---|
| `rank` | integer | 1-based position. |
| `subdomain` | string | Hostname (output=subdomains). |
| `domain` | string | The queried domain (output=subdomains). |
| `id` | string | certspotter issuance id (output=certificates). |
| `dns_names` | string[] | DNS names on the certificate (output=certificates). |
| `issuer` | string | Issuing CA (output=certificates). |
| `not_before` | string | Validity start (output=certificates). |
| `not_after` | string | Validity end (output=certificates). |
| `revoked` | boolean | Revocation flag (output=certificates). |

## Pricing

**$0.0004 per delivered record** ($0.4 per 1,000). A run that delivers nothing costs nothing, and failed rows are never billed. The $2/month free allowance covers roughly 5,000 records — no card required.

## Links

- This collector: https://quanticdata.io/collectors/certificate-transparency-api/
- All collectors: https://quanticdata.io/collectors/
- Docs: https://quanticdata.io/docs/
