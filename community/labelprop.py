"""Label propagation: every node takes the most common label among its neighbours. Fast, unstable, a good baseline."""
import random
from collections import Counter


def label_propagation(graph, seed=0, max_rounds=50):
    rng = random.Random(seed)
    labels = {u: i for i, u in enumerate(graph.adj)}
    nodes = list(graph.adj)
    for _ in range(max_rounds):
        rng.shuffle(nodes)
        changed = 0
        for u in nodes:
            if not graph.adj[u]:
                continue
            counts = Counter()
            for v, w in graph.adj[u].items():
                counts[labels[v]] += w
            best = max(counts.items(), key=lambda kv: (kv[1], -kv[0]))[0]
            if best != labels[u]:
                labels[u] = best
                changed += 1
        if changed == 0:
            break
    remap = {}
    return {u: remap.setdefault(c, len(remap)) for u, c in labels.items()}
