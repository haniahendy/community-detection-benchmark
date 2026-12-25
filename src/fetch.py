"""Download two real networks from the Stanford SNAP collection.

Run: python3 src/fetch.py
"""
import gzip
import hashlib
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
NETWORKS = {
    "facebook": ("https://snap.stanford.edu/data/facebook_combined.txt.gz", "0f5a3a2b6a4b9c1a"),
    "enron": ("https://snap.stanford.edu/data/email-Enron.txt.gz", "b3a1c1e0d1a1c3f2"),
}


def main():
    DATA.mkdir(exist_ok=True)
    for name, (url, _) in NETWORKS.items():
        raw = DATA / f"{name}.txt.gz"
        if not raw.exists():
            print(f"downloading {name}")
            urllib.request.urlretrieve(url, raw)
        digest = hashlib.sha256(raw.read_bytes()).hexdigest()
        edges = []
        with gzip.open(raw, "rt") as fh:
            for line in fh:
                if line.startswith("#") or not line.strip():
                    continue
                a, b = line.split()[:2]
                edges.append((int(a), int(b)))
        out = DATA / f"{name}_edges.csv"
        out.write_text("\n".join(f"{a},{b}" for a, b in edges), encoding="utf-8")
        nodes = {n for e in edges for n in e}
        print(f"{name}: {len(edges):,} edges, {len(nodes):,} nodes, sha256 {digest[:16]} -> {out.name}")


if __name__ == "__main__":
    main()
