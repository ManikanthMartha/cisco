# src/packettracer_generator.py
import json
from pathlib import Path

IN = Path("../output/topology.json")
OUT = Path("../output/pt_configs")
OUT.mkdir(parents=True, exist_ok=True)

def gen():
    topo = json.load(open(IN))
    for node, nd in topo["nodes"].items():
        lines = []
        lines.append(f"hostname {node}")
        for ifname, ifd in nd["interfaces"].items():
            ip = ifd.get("ip")
            if ip:
                # split 10.0.0.1/24 -> ip + mask
                addr, pref = ip.split("/")
                # convert prefix into mask
                import ipaddress
                mask = str(ipaddress.IPv4Network(f"0.0.0.0/{pref}").netmask)
                lines.append(f"interface {ifname}")
                lines.append(f" ip address {addr} {mask}")
                if ifd.get("mtu"): lines.append(f" mtu {ifd.get('mtu')}")
                if ifd.get("access_vlan"): lines.append(f" switchport access vlan {ifd.get('access_vlan')}")
                lines.append(" no shutdown")
        open(OUT/f"{node}_config.txt","w").write("\n".join(lines))
    print("Wrote PT config snippets to", OUT)

if __name__ == "__main__":
    gen()
