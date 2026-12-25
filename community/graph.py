"""A tiny undirected graph with weighted edges, enough for modularity work."""
from collections import defaultdict


class Graph:
    def __init__(self):
        self.adj = defaultdict(dict)
        self.selfloops = defaultdict(float)
        self._m2 = 0.0

    @classmethod
    def from_edges(cls, edges, weighted=False):
        g = cls()
        for edge in edges:
            if weighted:
                u, v, w = edge
            else:
                u, v = edge[0], edge[1]
                w = 1.0
            if u == v:
                continue
            g.adj[u][v] = g.adj[u].get(v, 0.0) + w
            g.adj[v][u] = g.adj[v].get(u, 0.0) + w
            g._m2 += 2 * w
        return g

    @property
    def nodes(self):
        return list(self.adj.keys())

    @property
    def degree(self):
        return {u: sum(nbrs.values()) + 2 * self.selfloops.get(u, 0.0) for u, nbrs in self.adj.items()}

    @property
    def total_weight(self):
        return self._m2 / 2.0

    def neighbors(self, u):
        return self.adj[u]

    def __len__(self):
        return len(self.adj)


def modularity(graph, partition):
    """Newman's modularity: sum over communities of (internal weight / m) - (degree sum / 2m)^2."""
    m = graph.total_weight
    if m == 0:
        return 0.0
    deg = graph.degree
    internal = defaultdict(float)
    tot = defaultdict(float)
    for u, comm in partition.items():
        tot[comm] += deg.get(u, 0.0)
        for v, w in graph.adj[u].items():
            if partition.get(v) == comm:
                internal[comm] += w
    q = 0.0
    for comm in tot:
        q += internal[comm] / (2 * m) - (tot[comm] / (2 * m)) ** 2
    return q
