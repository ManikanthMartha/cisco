# src/parse_configs.py
import os, re, json
from pathlib import Path
from utils import ip_and_prefix_from_string, network_of

CONF_DIR = Path("../Conf").resolve()
OUT = Path("../output")
OUT.mkdir(parents=True, exist_ok=True)

iface_re = re.compile(r'^interface\s+(\S+)', re.IGNORECASE)
ip_re = re.compile(r'ip address\s+(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)', re.IGNORECASE)
descr_re = re.compile(r'description\s+(.+)', re.IGNORECASE)
mtu_re = re.compile(r'mtu\s+(\d+)', re.IGNORECASE)
speed_re = re.compile(r'speed\s+(\d+)', re.IGNORECASE)
hostname_re = re.compile(r'^hostname\s+(\S+)', re.IGNORECASE)
switchport_access_re = re.compile(r'switchport access vlan\s+(\d+)', re.IGNORECASE)

def parse_config_file(path):
    device = {"interfaces": {}, "hostname": None, "raw": ""}
    current_iface = None
    with open(path) as f:
        for line in f:
            l = line.strip()
            device["raw"] += line
            m = hostname_re.match(l)
            if m:
                device["hostname"] = m.group(1)
            m = iface_re.match(l)
            if m:
                current_iface = m.group(1)
                device["interfaces"][current_iface] = {}
                continue
            if current_iface:
                m = ip_re.search(l)
                if m:
                    ip = ip_and_prefix_from_string(m.group(1), m.group(2))
                    device["interfaces"][current_iface]["ip"] = ip
                m = descr_re.search(l)
                if m:
                    device["interfaces"][current_iface]["description"] = m.group(1).strip()
                m = mtu_re.search(l)
                if m:
                    device["interfaces"][current_iface]["mtu"] = int(m.group(1))
                m = speed_re.search(l)
                if m:
                    try:
                        device["interfaces"][current_iface]["speed_mbps"] = int(m.group(1))
                    except: pass
                m = switchport_access_re.search(l)
                if m:
                    device["interfaces"][current_iface]["access_vlan"] = int(m.group(1))
    if not device["hostname"]:
        device["hostname"] = path.parent.name
    return device

def infer_links(devices):
    # Heuristic: if iface description mentions "to <device>" connect. Otherwise connect interfaces that share same network.
    links = []
    # build map of network -> (device,iface)
    net_map = {}
    for devname, dev in devices.items():
        for ifname, ifd in dev["interfaces"].items():
            ip = ifd.get("ip")
            if ip:
                net = network_of(ip)
                if net:
                    net_map.setdefault(net, []).append((devname, ifname))
    # connect interfaces on same network
    for net, endpoints in net_map.items():
        if len(endpoints) >= 2:
            for i in range(len(endpoints)-1):
                a = endpoints[i]; b = endpoints[i+1]
                links.append({"endpoints":[f"{a[0]}:{a[1]}", f"{b[0]}:{b[1]}"], "network": net})
    # also parse descriptions like "to R2"
    for devname, dev in devices.items():
        for ifname, ifd in dev["interfaces"].items():
            descr = ifd.get("description","")
            m = re.search(r'\bto\s+([A-Za-z0-9_-]+)', descr, re.IGNORECASE)
            if m:
                other = m.group(1)
                # try to find an interface of other that mentions this device in description or shares network
                for o_if, o_ifd in devices.get(other, {}).get("interfaces", {}).items():
                    links.append({"endpoints":[f"{devname}:{ifname}", f"{other}:{o_if}"], "note":"from-desc"})
    # dedupe links
    unique = []
    seen = set()
    for l in links:
        a,b = sorted(l["endpoints"])
        key = (a,b)
        if key in seen: continue
        seen.add(key)
        unique.append(l)
    return unique

def main():
    devices = {}
    for devdir in CONF_DIR.iterdir():
        if devdir.is_dir():
            cfg = devdir / "config.dump"
            if cfg.exists():
                devices[devdir.name] = parse_config_file(cfg)
    topology = {"nodes": {}, "links": []}
    for name, d in devices.items():
        # role guess: core if hostname contains R and has many interfaces
        role = "router" if any("Gig" in ifn or "Serial" in ifn for ifn in d["interfaces"]) else "switch"
        topology["nodes"][name] = {"type": role, "interfaces": d["interfaces"]}
    topology["links"] = infer_links(topology["nodes"])
    with open(OUT / "topology.json", "w") as f:
        json.dump(topology, f, indent=2)
    print("Wrote output/topology.json")

if __name__ == "__main__":
    main()