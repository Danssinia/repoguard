import re
from urllib.parse import urlsplit


def parse_github_url(url: str) -> tuple[str, str]:
    """Return (owner, name) for a GitHub repository URL, or raise ValueError."""
    parts = urlsplit(url)

    # TODO
    # Check 1 - raise ValueError unless the scheme is https.
    if parts.scheme != "https":
        raise ValueError("URL must start with https://")
    # Check 2 - the host
    if parts.netloc != "github.com":
        raise ValueError("Only github.com repositories are supported")
    # Check 3 - the number of path segments
    pieces = parts.path.strip("/").split("/")
    if len(pieces) != 2:
        raise ValueError("URL must look like https://github.com/owner/name")
    # Check 4 - the characters allowed in owner and name
    owner, name = pieces
    name = name.removesuffix(".git")

    if not re.fullmatch(r"[A-Za-z0-9-]+", owner):
        raise ValueError("Owner contains invalid characters")

    if not re.fullmatch(r"[A-Za-z0-9._-]+", name):
        raise ValueError("Name Contains invalid characters")

    if name in {".", ".."}:
        raise ValueError("URL must look like https://github.com/owner/name")
    return owner, name

    raise NotImplementedError("parse_github_url is not finished")
