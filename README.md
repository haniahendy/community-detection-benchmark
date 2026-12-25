# Community detection from scratch, and where the modularity score lies

Louvain and label propagation, written in plain Python with no graph library, benchmarked on two real networks and on
planted-partition graphs where the right answer is known. The headline: on a planted graph Louvain recovers the
communities exactly (NMI 1.000), on Facebook it finds 16 communities at modularity 0.835, and on Enron it returns
1,258 communities for 36,692 people, which is a result no analyst should quote as "1,258 teams".

No dashboard. A library (`community/`), a benchmark, tests, and the numbers below.

## The question

Given a network, can we find its communities without being told how many there are? Louvain does it greedily by
modularity, and it is fast enough to run on a laptop. The interesting questions are whether the implementation is
correct, how much better it is than the cheap baseline, and what the output actually means when the network is a real
one rather than a planted one.

## The library

```python
from community import Graph, louvain, label_propagation, modularity, nmi

g = Graph.from_edges([(0, 1), (1, 2), (2, 3), (3, 0), (2, 4)])
partition, levels = louvain(g, seed=0)      # {node: community_id}
print(modularity(g, partition))
```

- **Louvain**: greedy local moving of nodes between neighbouring communities, then each community collapsed into one
  node and the process repeated. Internal weight is carried as self-loops so the modularity arithmetic stays exact
  across levels, which is the part that is easy to get wrong.
- **Label propagation**: every node adopts its neighbours' most common label, in random order. Two lines of logic, a
  useful baseline, and no stability guarantee at all.
- **Metrics**: Newman's modularity and normalised mutual information against a known partition.

## Data

| | |
|---|---|
| Facebook | SNAP `facebook_combined.txt.gz`, 4,039 nodes, 88,234 edges (anonymised ego network) |
| Enron | SNAP `email-Enron.txt.gz`, 36,692 nodes, 183,831 edges (email exchange) |
| Synthetic | planted partition, 6 communities of 60 nodes, p_in 0.25, p_out 0.004 |
| Snapshot | downloaded 2026-12-25, sha256 `125e84db872eeba4` and `55cfead79b1f0161` |

## Results

Mean over three seeds. Higher modularity is better; it is a score, not a truth.

| Network | Method | Modularity | Communities | Time |
|---|---|---|---|---|
| Facebook (4,039 nodes) | Louvain | **0.835** | 16 | 0.3 s |
| Facebook | label propagation | 0.728 | 11 | 0.2 s |
| Enron (36,692 nodes) | Louvain | **0.617** | 1,258 | 3.1 s |
| Enron | label propagation | 0.341 | 1,614 | 2.8 s |

On the planted graphs, where the answer is known: Louvain NMI **1.000**, label propagation **0.978**. So the
implementation recovers communities it should recover, and the baseline is not far behind when the structure is
obvious.

## What the numbers do not mean

- **1,258 communities in Enron is an artefact of the resolution, not a finding.** Modularity has a resolution limit:
  it prefers many small communities on large sparse graphs. The score is 0.617 because Louvain is doing exactly what
  modularity asks, and modularity is asking for small pieces.
- **Modularity can be gamed.** A partition with higher modularity is not more meaningful; on random graphs the maximum
  modularity partition is still junk. There is no null model check in this repo.
- **Label propagation is unstable.** Different seeds give different community counts on the same graph; the 11
  communities on Facebook are one draw, not a property of the network.
- **The synthetic graphs are easy.** p_in 0.25 against p_out 0.004 is a clean separation. Real difficulty lives near
  the detectability threshold, which this benchmark does not probe.
- **No overlapping communities, no directed or signed edges, no weighted evaluation.** The library handles weighted
  edges but the benchmark only uses unweighted ones.

## Run it

```bash
python3 src/fetch.py      # downloads both SNAP files, checks the sha256, writes edge lists
python3 src/benchmark.py  # writes results/real.csv, synthetic.csv, summary.json and prints the tables
python3 tests/test_community.py   # 17 checks
```

Standard library only for the algorithms; pandas is used to write the result tables.

## Layout

```
community/graph.py     undirected weighted graph and modularity
community/louvain.py   local moving plus aggregation
community/labelprop.py label propagation baseline
community/metrics.py   normalised mutual information
src/                   fetch, synthetic generator, benchmark
results/               real.csv, synthetic.csv, summary.json
```

Code: MIT (see `LICENSE`). Data: SNAP, attributed above.
