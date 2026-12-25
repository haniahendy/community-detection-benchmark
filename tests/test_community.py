"""Tests for the graph, modularity, Louvain, label propagation and NMI."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from community import Graph, label_propagation, louvain, modularity, nmi  # noqa: E402
from synthetic import planted_partition  # noqa: E402

failures = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ("" if cond else f"  <- {detail}"))
    if not cond:
        failures.append(name)


cycle = Graph.from_edges([(0, 1), (1, 2), (2, 3), (3, 0)])
check("modularity of one community is zero", abs(modularity(cycle, {u: 0 for u in cycle.nodes})) < 1e-12)
check("modularity of all singletons is negative", modularity(cycle, {u: i for i, u in enumerate(cycle.nodes)}) < 0)
check("two pairs on a 4-cycle is zero", abs(modularity(cycle, {0: 0, 1: 0, 2: 1, 3: 1})) < 1e-12)
weighted = Graph.from_edges([(0, 1, 2.0), (1, 2, 1.0)], weighted=True)
check("weighted modularity matches the hand calculation", abs(modularity(weighted, {0: 0, 1: 0, 2: 1}) + 0.0556) < 0.001,
      round(modularity(weighted, {0: 0, 1: 0, 2: 1}), 4))
check("self loops are ignored on load", len(Graph.from_edges([(0, 0), (0, 1)]).adj[0]) == 1)

edges, truth = planted_partition(seed=5)
g = Graph.from_edges(edges)
part, levels = louvain(g, seed=5)
check("louvain recovers the planted partition", nmi(part, truth) > 0.95, round(nmi(part, truth), 3))
check("louvain finds the right number of communities", len(set(part.values())) == len(set(truth.values())),
      len(set(part.values())))
check("louvain beats label propagation on modularity", modularity(g, part) > modularity(g, label_propagation(g, seed=5)))
check("louvain uses more than one level", levels >= 1, levels)

again, _ = louvain(g, seed=5)
check("louvain is deterministic for a fixed seed", again == part)

check("nmi of identical labelings is 1", abs(nmi({0: 0, 1: 0, 2: 1}, {0: 5, 1: 5, 2: 9}) - 1.0) < 1e-12)
check("nmi of unrelated labelings is low", nmi({0: 0, 1: 1, 2: 0, 3: 1}, {0: 0, 1: 0, 2: 1, 3: 1}) < 0.3)

empty = Graph()
check("an empty graph has zero modularity", modularity(empty, {}) == 0.0)
iso = Graph.from_edges([(0, 1)])
iso.adj.setdefault(9, {})
check("an isolated node gets its own community", len(set(louvain(iso, seed=1)[0].values())) == 2)

print()
if failures:
    print(f"{len(failures)} check(s) failed: {', '.join(failures)}")
    sys.exit(1)
print("all checks passed")
