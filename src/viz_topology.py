# src/viz_topology.py
import json
import networkx as nx
import matplotlib.pyplot as plt
from pathlib import Path

IN = Path("../output/topology.json")
OUT = Path("../output")
OUT.mkdir(exist_ok=True)

def load():
    with open(IN) as f:
        return json.load(f)

def draw(topo):
    G = nx.Graph()
    for node, nd in topo["nodes"].items():
        G.add_node(node, type=nd.get("type","device"))
    for l in topo.get("links",[]):
        if len(l["endpoints"])==2:
            a,b = l["endpoints"]
            a_node = a.split(":")[0]; b_node = b.split(":")[0]
            G.add_edge(a_node, b_node)
    plt.figure(figsize=(10,6))
    pos = nx.spring_layout(G, seed=42)
    types = nx.get_node_attributes(G,"type")
    color_map = []
    for n in G.nodes():
        t = types.get(n,"device")
        if t=="router": color_map.append("red")
        elif t=="switch": color_map.append("blue")
        else: color_map.append("gray")
    nx.draw(G, pos, with_labels=True, node_color=color_map, node_size=800)
    plt.title("Inferred topology")
    outp = OUT/"topology.png"
    plt.savefig(outp, dpi=150)
    print("Saved", outp)

if __name__ == "__main__":
    topo = load()
    draw(topo)
