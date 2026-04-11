import os
import socket
from typing import Any, Optional


_ORIGINAL_GETADDRINFO = socket.getaddrinfo
_IPV4_PATCHED = False


def _is_enabled(value: Optional[str]) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on"}


def force_ipv4_dns() -> None:
    """Force Python socket resolution to return IPv4 addresses only."""
    global _IPV4_PATCHED

    if _IPV4_PATCHED:
        return

    def ipv4_only_getaddrinfo(*args: Any, **kwargs: Any):
        if len(args) >= 3:
            mutable_args = list(args)
            mutable_args[2] = socket.AF_INET
            return _ORIGINAL_GETADDRINFO(*mutable_args, **kwargs)

        kwargs["family"] = socket.AF_INET
        return _ORIGINAL_GETADDRINFO(*args, **kwargs)

    socket.getaddrinfo = ipv4_only_getaddrinfo
    _IPV4_PATCHED = True


def configure_network() -> None:
    """
    Apply network workarounds controlled by environment variables.

    Set HF_FORCE_IPV4=true to force IPv4 DNS resolution before creating
    Hugging Face clients.
    """
    if _is_enabled(os.getenv("HF_FORCE_IPV4")):
        force_ipv4_dns()
