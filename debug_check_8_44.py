import data_loader
import network_model
import networkx as nx

# Load data
nodes_df, edges_df, demand_df = data_loader.load_network_data()
ag = network_model.AgOrtami()
G = ag.verileri_yukle_ve_agi_kur()

src = 8
dst = 44
target_bw = 200.0

print(f"Checking Path {src} -> {dst} with Demand {target_bw} Mbps")

if not G.has_node(src):
    print(f"Error: Source node {src} not in graph!")
if not G.has_node(dst):
    print(f"Error: Destination node {dst} not in graph!")

# Check connectivity regardless of BW
if nx.has_path(G, src, dst):
    print("Physical path exists.")
    shortest = nx.shortest_path(G, src, dst)
    print(f"Shortest physical path: {shortest}")
else:
    print("NO physical path between nodes!")

# Check neighbors of 8
print(f"Neighbors of {src}:")
for n in G.neighbors(src):
    bw = G[src][n]['bant_genisligi']
    print(f"  -> {n} (BW: {bw} Mbps)")

# Filter graph for bandwidth
valid_edges = [
    (u, v) for u, v, d in G.edges(data=True) 
    if d['bant_genisligi'] >= target_bw
]
G_filtered = G.edge_subgraph(valid_edges)

if nx.has_path(G_filtered, src, dst):
    print("SUCCESS: Path exists with required bandwidth!")
    path = nx.shortest_path(G_filtered, src, dst)
    print(f"Valid Path: {path}")
else:
    print("FAILURE: No path with required bandwidth.")
    # Analyze why
    if src in G_filtered.nodes:
        reachable = len(nx.descendants(G_filtered, src))
        print(f"Node {src} can reach {reachable} nodes in filtered graph.")
    else:
        print(f"Node {src} is isolated in filtered graph (All links < {target_bw} Mbps).")
