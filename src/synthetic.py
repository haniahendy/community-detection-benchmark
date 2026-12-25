"""Planted-partition graphs with a known answer, so accuracy can be measured rather than guessed."""
import random


def planted_partition(n_communities=6, size=60, p_in=0.25, p_out=0.004, seed=0):
    rng = random.Random(seed)
    truth = {}
    for c in range(n_communities):
        for i in range(size):
            truth[c * size + i] = c
    n = n_communities * size
    edges = []
    for u in range(n):
        for v in range(u + 1, n):
            same = truth[u] == truth[v]
            if rng.random() < (p_in if same else p_out):
                edges.append((u, v))
    return edges, truth
