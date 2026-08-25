"""Minimal Certificate Transparency (subdomains) API call — one typed row per record.

Docs & schema: https://quanticdata.io/collectors/certificate-transparency-api/
"""
import json
import os

import requests

API = "https://api.quanticdata.io/v1/scraper/collectors/certificate_transparency/run"
KEY = os.environ["QD_API_KEY"]  # https://quanticdata.io/

payload = {
        "domain": "github.com",
        "output": "subdomains",
        "max_results": 100
    }

r = requests.post(
    API,
    headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
    json=payload,
    timeout=180,
)
r.raise_for_status()
data = r.json()["payload"]

for row in data["results"]:
    print(row.get("subdomain"), row.get("domain"), row.get("id"))
print(f"{len(data['results'])} records, cost ${data['cost']}")
