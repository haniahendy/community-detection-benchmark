"""Louvain community detection: greedy local moving, then aggregation, repeated until the gain stops.

Deterministic for a given seed: nodes are visited in a shuffled order that the seed fixes.
"""
import random
from collections import defaultdict


def _local_moving(graph, partition, rng, max_passes=100):
    """Move each node to the neighbouring community that increases modularity most, until nothing moves."""
    deg = graph.degree
    m2 = 2 * graph.total_weight
    if m2 == 0:
        return partition, 0.0
    comm_tot = defaultdict(float)
    for u, c in partition.items():
        comm_tot[c] += deg[u]

    total_moved = 0
    for _ in range(max_passes):
        moved = 0
        nodes = list(graph.adj.keys())
        rng.shuffle(nodes)
        for u in nodes:
            current = partition[u]
            nbrs = graph.adj[u]
            weights = defaultdict(float)
            for v, w in nbrs.items():
                weights[partition[v]] += w
            deg_u = deg[u]

            comm_tot[current] -= deg_u
            best_comm = current
            best_gain = weights.get(current, 0.0) - comm_tot[current] * deg_u / m2
            for comm, w in weights.items():
                gain = w - comm_tot.get(comm, 0.0) * deg_u / m2
                if gain > best_gain + 1e-12:
                    best_gain, best_comm = gain, comm
            comm_tot[best_comm] += deg_u
            if best_comm != current:
                partition[u] = best_comm
                moved += 1
        total_moved += moved
        if moved == 0:
            break
    return partition, total_moved


def _aggregate(graph, partition):
    """Collapse each community into one node, keeping the total weight between communities."""
    mapping = {}
    for u in graph.adj:
        mapping.setdefault(partition[u], len(mapping))
    edges = defaultdict(float)
    internal = defaultdict(float)
    for u, nbrs in graph.adj.items():
        cu = mapping[partition[u]]
        internal[cu] += graph.selfloops.get(u, 0.0)
        for v, w in nbrs.items():
            cv = mapping[partition[v]]
            if cu == cv:
                internal[cu] += w / 2
            elif cu < cv:
                edges[(cu, cv)] += w
    from .graph import Graph
    agg = Graph()
    for (cu, cv), w in edges.items():
        agg.adj[cu][cv] = w
        agg.adj[cv][cu] = w
        agg._m2 += 2 * w
    for cu in mapping.values():
        agg.adj.setdefault(cu, {})
    for cu, w in internal.items():
        agg.selfloops[cu] = w
    agg._m2 = graph._m2   # total weight is invariant: internal edges still count towards 2m
    return agg, mapping


def louvain(graph, seed=0, max_levels=20):
    """Return {node: community_id} and the number of levels used.

    Each level moves nodes between communities, then collapses each community into a single node and repeats on the
    smaller graph. The partition is lifted back to the original nodes at the end.
    """
    rng = random.Random(seed)
    current = graph
    membership = {u: u for u in graph.adj}   # original node -> node id in the current level graph
    levels = 0
    for _ in range(max_levels):
        partition = {u: u for u in current.adj}
        partition, moved = _local_moving(current, partition, rng)
        if moved == 0:
            break
        current, mapping = _aggregate(current, partition)
        membership = {u: mapping[partition[c]] for u, c in membership.items()}
        levels += 1
    remap = {}
    out = {}
    for u in graph.adj:
        c = membership[u]
        if c not in remap:
            remap[c] = len(remap)
        out[u] = remap[c]
    return out, levels
