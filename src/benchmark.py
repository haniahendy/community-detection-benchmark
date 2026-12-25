"""Compare Louvain and label propagation on two real networks and on planted-partition graphs.

Run: python3 src/benchmark.py
"""
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from community import Graph, label_propagation, louvain, modularity, nmi  # noqa: E402
from synthetic import planted_partition  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "results"
SEEDS = [1, 2, 3]


def load_edges(name):
    return [tuple(map(int, line.split(","))) for line in (DATA / f"{name}_edges.csv").read_text().splitlines()]


def run_real(name, edges):
    graph = Graph.from_edges(edges)
    rows = []
    for seed in SEEDS:
        t = time.time()
        part, levels = louvain(graph, seed=seed)
        q_l = modularity(graph, part)
        t_l = time.time() - t
        t = time.time()
        lp = label_propagation(graph, seed=seed)
        q_p = modularity(graph, lp)
        t_p = time.time() - t
        rows.append({"dataset": name, "seed": seed, "nodes": len(graph),
                     "edges": sum(len(v) for v in graph.adj.values()) // 2,
                     "louvain_q": round(q_l, 4), "louvain_communities": len(set(part.values())),
                     "louvain_seconds": round(t_l, 2), "louvain_levels": levels,
                     "labelprop_q": round(q_p, 4), "labelprop_communities": len(set(lp.values())),
                     "labelprop_seconds": round(t_p, 2)})
    return rows


def run_synthetic():
    rows = []
    for seed in SEEDS:
        edges, truth = planted_partition(seed=seed)
        graph = Graph.from_edges(edges)
        part, levels = louvain(graph, seed=seed)
        lp = label_propagation(graph, seed=seed)
        rows.append({"dataset": f"planted-{seed}", "seed": seed, "nodes": len(graph),
                     "edges": len(edges), "true_communities": len(set(truth.values())),
                     "louvain_nmi": round(nmi(part, truth), 3), "louvain_communities": len(set(part.values())),
                     "labelprop_nmi": round(nmi(lp, truth), 3), "labelprop_communities": len(set(lp.values()))})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    real = []
    for name in ("facebook", "enron"):
        real.extend(run_real(name, load_edges(name)))
    synth = run_synthetic()
    (OUT / "real.csv").write_text("\n".join(",".join(map(str, r.values())) for r in []) or "", encoding="utf-8")
    import pandas as pd
    real_df = pd.DataFrame(real)
    synth_df = pd.DataFrame(synth)
    real_df.to_csv(OUT / "real.csv", index=False)
    synth_df.to_csv(OUT / "synthetic.csv", index=False)
    (OUT / "summary.json").write_text(json.dumps({"real": real, "synthetic": synth}, indent=1), encoding="utf-8")

    for name in ("facebook", "enron"):
        sub = real_df[real_df["dataset"] == name]
        print(f"\n== {name} ==  nodes {sub['nodes'].iloc[0]:,}  edges {sub['edges'].iloc[0]:,}")
        print(f"  louvain       Q {sub['louvain_q'].mean():.3f}  communities {sub['louvain_communities'].mean():.0f}"
              f"  {sub['louvain_seconds'].mean():.1f}s")
        print(f"  labelprop     Q {sub['labelprop_q'].mean():.3f}  communities {sub['labelprop_communities'].mean():.0f}"
              f"  {sub['labelprop_seconds'].mean():.1f}s")
    print("\n== planted partitions ==")
    print(f"  louvain NMI   {synth_df['louvain_nmi'].mean():.3f}")
    print(f"  labelprop NMI {synth_df['labelprop_nmi'].mean():.3f}")
    print(f"\nwrote {OUT.relative_to(ROOT)}/real.csv, synthetic.csv, summary.json")


if __name__ == "__main__":
    main()
