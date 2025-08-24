# src/utils.py
import ipaddress
from typing import Optional, Tuple

def ip_and_prefix_from_string(ip_str, mask_str):
    """Return ipaddress.IPv4Interface like '10.0.0.1/24' from '10.0.0.1' and '255.255.255.0'."""
    try:
        net = ipaddress.IPv4Network(f"0.0.0.0/{mask_str}", strict=False)
        prefix = net.prefixlen
        return f"{ip_str}/{prefix}"
    except Exception:
        return None

def network_of(ip_with_prefix: str) -> Optional[str]:
    try:
        return str(ipaddress.ip_network(ip_with_prefix, strict=False).network_address) + "/" + str(ipaddress.ip_network(ip_with_prefix, strict=False).prefixlen)
    except Exception:
        return None

def overlaps(a: str, b: str) -> bool:
    na = ipaddress.ip_network(a, strict=False)
    nb = ipaddress.ip_network(b, strict=False)
    return na.overlaps(nb)
