import networkx as nx
from time import monotonic
start = monotonic()


def build_graph(walkable, n=1):
    G = nx.Graph()
    for x, y in walkable:
        for dx, dy in [(n, 0), (-n, 0), (0, n), (0, -n)]:
            nx_pos = (x+dx, y+dy)
            if nx_pos in walkable:
                G.add_edge((x, y), nx_pos, weight=n)
    return G

walkable = {(x, y) for x in range(0, 120, 1) for y in range(0, 120, 1)}

# G = build_graph(walkable, n=1)

A = (0, 0)
B = (119, 119)

# path = nx.shortest_path(G, source=A, target=B, weight="weight")
# print(path)
G = nx.Graph()
G.add_edge((0, 0), (0, 1), weight=1)
G.add_edge((0, 0), (1, 0), weight=1)
G.add_edge((0, 1), (0, 2), weight=1)
G.add_edge((0, 2), (0, 3), weight=1)
G.add_edge((0, 3), (0, 4), weight=1)
G.add_edge((1, 0), (1, 1), weight=1)
G.add_edge((1, 1), (1, 2), weight=1)
G.add_edge((1, 2), (1, 3), weight=1)
G.add_edge((1, 3), (1, 4), weight=1)
G.add_edge((1, 4), (0, 4), weight=1)
# print(G.graph)
# print(G.edges())
# exit()
path = nx.shortest_path(G, source=(0, 0), target=(0, 4), weight="weight")
print(path)
print(monotonic() - start)