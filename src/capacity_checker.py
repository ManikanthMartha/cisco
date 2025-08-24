import json
import os

TRAFFIC_PROFILE = {
    "PC": {"normal": 20, "peak": 50},       # Mbps
    "Laptop": {"normal": 30, "peak": 70},
    "Server": {"normal": 100, "peak": 500},
}

def load_topology(file="topology.json"):
    if not os.path.exists(file):
        raise FileNotFoundError("Run parse_configs.py first to generate topology.json")
    with open(file, "r") as f:
        return json.load(f)

def estimate_traffic(device_type, mode="peak"):
    """Return expected traffic for an endpoint"""
    if device_type in TRAFFIC_PROFILE:
        return TRAFFIC_PROFILE[device_type][mode]
    return 10  # default for unknown devices

def check_capacity(topology, mode="peak"):
    """
    For each link, compare demand vs. capacity
    """
    print(f"\n=== Capacity Check Report (mode={mode}) ===")

    issues = []

    for link in topology.get("links", []):
        src = link["src"]
        dst = link["dst"]
        speed = link.get("speed_mbps", 100)

        # naive traffic estimate:
        demand = 0
        for dev in [src, dst]:
            if "PC" in dev:
                demand += estimate_traffic("PC", mode)
            elif "Laptop" in dev:
                demand += estimate_traffic("Laptop", mode)
            elif "Server" in dev:
                demand += estimate_traffic("Server", mode)

        status = f"{src} <-> {dst} | capacity={speed} Mbps | demand={demand} Mbps"

        if demand > speed:
            msg = f"[OVERLOAD] {status} → Recommend rerouting some traffic via backup path."
            print(msg)
            issues.append(msg)
        else:
            print(f"[OK] {status}")

    return issues


if __name__ == "__main__":
    topo = load_topology("../output/topology.json")
    issues = check_capacity(topo, mode="peak")

    if issues:
        print("\nSuggested Action Plan:")
        print("- Use secondary paths (e.g., R1–R2–R3) for low-priority traffic.")
        print("- Consider upgrading link speeds where feasible.\n")
    else:
        print("\nAll links have sufficient capacity for expected traffic.\n")
