"""Subdomain Finder: Subdomain finder for Python and the command line: every hostname of a domain found in Certificate Transparency logs, with certificate count, first and last seen and issuers, or one row per certificate with its validity, as JSON or CSV. Free and open source, passive, no wordlists; sign in with your QuanticData account.

    from quanticdata_subdomain_finder import SubdomainFinder

    scraper = SubdomainFinder()   # saved login (`subdomain-finder login`) or QUANTICDATA_API_KEY
    run = scraper.subdomains(...)   # subdomains and certificates of a domain from Certificate Transparency logs
"""

from typing import Any, Dict, Optional, Sequence, Union

from ._qd.client import Client, Run
from ._qd.errors import (APIError, AuthError, InsufficientCredit, InvalidInput, JobFailed, JobTimeout,
                         QuanticDataError, RateLimited)
from ._qd.output import write

__version__ = "0.1.0"
__all__ = ["SubdomainFinder", "Run", "write", "APIError", "AuthError", "InsufficientCredit", "InvalidInput",
           "JobFailed", "JobTimeout", "QuanticDataError", "RateLimited", "__version__"]


def _as_list(value: Any) -> Any:
    if value is None or isinstance(value, (list, tuple)):
        return list(value) if value is not None else None
    return [value]


class SubdomainFinder:
    """Subdomain Finder on the QuanticData Data API.

    Every method runs one collector and returns a :class:`Run`: iterate it for the
    rows (plain dicts, typed in ``types``), or save it with ``to_csv()``,
    ``to_json()``, ``to_jsonl()`` or ``to_dataframe()``.
    """

    def __init__(self, api_key: Optional[str] = None, *, timeout: float = 180.0) -> None:
        self.client = Client(api_key, user_agent="subdomain-finder/0.1.0 (+https://github.com/quantumproxies/subdomain-finder)", timeout=timeout)

    def subdomains(
        self, domain: str,
        *,
        output_field: Optional[str] = 'subdomains',
        include_subdomains: Optional[bool] = None,
        max_results: Optional[int] = None,
        wait: bool = True,
        timeout: float = 900.0,
    ) -> Run:
        """Hostnames and certificates of a domain from Certificate Transparency logs. With --output-field subdomains you get one row per distinct hostname, with how many certificates name it, first and last seen and the issuing authorities; the default, certificates, gives one row per certificate with its DNS names, issuer and validity.

        Args:
            domain: Bare domain, e.g. quanticdata.io.
            output_field: subdomains: one row per distinct hostname. certificates (the default): one row per certificate. One of: certificates, subdomains.
            include_subdomains: Also read the certificates issued for names under the domain, wildcards included (default on).
            max_results: How many records to deliver at most (1–500). You pay only for delivered records.
            wait: False starts the run in the background and returns its id at once.
            timeout: seconds to wait for a background run before giving up.

        Returns up to 500 rows, one per record: see ``types.CertificateTransparencyRow``.
        """
        payload = {
            "domain": domain,
            "output": output_field,
            "include_subdomains": include_subdomains,
            "max_results": max_results,
        }
        return self.client.run_collector("certificate_transparency", payload, wait=wait, timeout=timeout)
