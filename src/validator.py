# src/validator.py
import json, sys
from pathlib import Path
from utils import network_of, overlaps
from tabulate import tabulate

IN = Path("../output/topology.json")
OUT = Path("../output")
OUT.mkdir(exist_ok=True)

def load_topology():
    with open(IN) as f:
        return json.load(f)

def check_duplicate_ips(topology):
    seen = {}
    issues = []
    for node, nd in topology["nodes"].items():
        for ifname, ifd in nd["interfaces"].items():
            ip = ifd.get("ip")
            if ip:
                if ip in seen:
                    issues.append({"type":"duplicate_ip", "ip":ip, "devices":[seen[ip], f"{node}:{ifname}"]})
                else:
                    seen[ip] = f"{node}:{ifname}"
    return issues

def check_subnet_overlaps(topology):
    nets = {}
    issues = []
    for node, nd in topology["nodes"].items():
        for ifname, ifd in nd["interfaces"].items():
            ip = ifd.get("ip")
            if ip:
                net = network_of(ip)
                for existing, info in nets.items():
                    if overlaps(existing, net):
                        issues.append({"type":"overlap", "net_a":existing, "net_b":net, "devices":[info, f"{node}:{ifname}"]})
                nets[net] = f"{node}:{ifname}"
    return issues

def check_mtu_mismatch(topology):
    issues=[]
    for l in topology.get("links",[]):
        eps = l["endpoints"]
        if len(eps) != 2: continue
        a_node,a_if = eps[0].split(":")
        b_node,b_if = eps[1].split(":")
        a_mtu = topology["nodes"][a_node]["interfaces"][a_if].get("mtu")
        b_mtu = topology["nodes"][b_node]["interfaces"][b_if].get("mtu")
        if a_mtu and b_mtu and a_mtu != b_mtu:
            issues.append({"type":"mtu_mismatch", "link":eps, "mtus":[a_mtu,b_mtu]})
    return issues

def run_all():
    topo = load_topology()
    rep = {}
    rep["duplicate_ips"] = check_duplicate_ips(topo)
    rep["overlaps"] = check_subnet_overlaps(topo)
    rep["mtu"] = check_mtu_mismatch(topo)
    with open(OUT/"validator_report.json","w") as f:
        json.dump(rep, f, indent=2)
    # print human summary
    print("Validator Summary:")
    for k,v in rep.items():
        print(f"- {k}: {len(v)} issues")
    # nice table for duplicates
    if rep["duplicate_ips"]:
        print("\nDuplicate IPs:")
        rows = [(x["ip"], ", ".join(x["devices"])) for x in rep["duplicate_ips"]]
        print(tabulate(rows, headers=["IP","Devices"]))
    if rep["mtu"]:
        print("\nMTU mismatches:")
        for i in rep["mtu"]:
            print(i)
    print("\nFull JSON report written to output/validator_report.json")

if __name__ == "__main__":
    run_all()
