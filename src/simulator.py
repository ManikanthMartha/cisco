# src/simulator.py
import json, threading, time
import networkx as nx
from pathlib import Path

IN = Path("../output/topology.json")
OUT = Path("../output")
OUT.mkdir(exist_ok=True)

class DeviceThread(threading.Thread):
    def __init__(self, name, interfaces, bus, graph):
        super().__init__(daemon=True)
        self.name = name
        self.interfaces = interfaces
        self.bus = bus
        self.graph = graph
        self.neighbors = []

    def run(self):
        # simple neighbor discovery: look at graph adjacency
        # pretend sending hello, then read neighbors
        time.sleep(0.1)
        self.neighbors = list(self.graph.adj[self.name])
        print(f"[{self.name}] discovered neighbors: {self.neighbors}")

def main():
    topo = json.load(open(IN))
    G = nx.Graph()
    for node in topo["nodes"].keys(): G.add_node(node)
    for l in topo.get("links",[]):
        if len(l["endpoints"])==2:
            a_node = l["endpoints"][0].split(":")[0]
            b_node = l["endpoints"][1].split(":")[0]
            G.add_edge(a_node, b_node)
    # spawn threads
    threads = []
    for node, nd in topo["nodes"].items():
        t = DeviceThread(node, nd["interfaces"], bus=None, graph=G)
        t.start()
        threads.append(t)
    for t in threads: t.join(timeout=0.5)
    print("\n--- Running link-failure simulation: taking first link down ---")
    # pick first edge
    edges = list(G.edges())
    if not edges:
        print("No edges to fail")
        return
    fail_edge = edges[0]
    print("Failing link:", fail_edge)
    G.remove_edge(*fail_edge)
    # compute reachability for each node to every other node; list affected pairs
    affected = []
    for a in list(G.nodes()):
        for b in list(G.nodes()):
            if a==b: continue
            try:
                nx.shortest_path(G, a, b)
            except nx.NetworkXNoPath:
                affected.append((a,b))
    # write to log
    log = OUT/"simulator_log.txt"
    with open(log,"w") as f:
        f.write("Link failed: %s\n" % (str(fail_edge),))
        f.write("Affected pairs (src,dst):\n")
        for p in affected: f.write(str(p)+"\n")
    print("Simulator wrote", log)
    print("Affected pairs count:", len(affected))

if __name__ == "__main__":
    main()
