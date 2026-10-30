"""Row types of each command, for editors and type checkers (rows are plain dicts)."""

from typing import Any, Dict, List, Optional

try:  # Python 3.8+
    from typing import TypedDict
except ImportError:  # pragma: no cover
    from typing_extensions import TypedDict  # type: ignore


class CertificateTransparencyRow(TypedDict, total=False):
    """One row of `subdomain-finder subdomains` (certificate_transparency v1.1.2)."""

    rank: int
    """1-based position."""
    subdomain: Optional[str]
    """Hostname, as named on the certificates; wildcard names such as *.example.com included (subdomains)."""
    domain: Optional[str]
    """The queried domain (output=subdomains)."""
    id: Optional[str]
    """Certificate issuance id (certificates)."""
    dns_names: List[str]
    """DNS names on the certificate (output=certificates)."""
    issuer: Optional[str]
    """Issuing CA (output=certificates)."""
    not_before: Optional[str]
    """Validity start (output=certificates)."""
    not_after: Optional[str]
    """Validity end (output=certificates)."""
    revoked: Optional[bool]
    """Revocation flag (output=certificates)."""
    issuer_dn: Optional[str]
    """Issuer distinguished name (certificates)."""
    validity_days: Optional[int]
    """Validity window in days (certificates)."""
    expired: Optional[bool]
    """Whether the certificate has expired (certificates)."""
    wildcard: Optional[bool]
    """Whether it covers a wildcard name (certificates)."""
    pubkey_sha256: Optional[str]
    """SHA-256 of the public key (certificates)."""
    certificates: Optional[int]
    """How many certificates name this hostname (subdomains)."""
    first_seen: Optional[str]
    """Earliest certificate for this hostname (subdomains)."""
    last_seen: Optional[str]
    """Latest certificate for this hostname (subdomains)."""
    issuers: Optional[List[str]]
    """Certificate authorities that issued for this hostname (subdomains)."""
