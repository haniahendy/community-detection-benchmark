"""Modularity is in graph.py; this adds normalised mutual information for the synthetic case."""
import math
from collections import Counter


def nmi(a, b):
    """Normalised mutual information between two labelings, 1.0 when they agree up to relabelling."""
    keys = sorted(set(a) & set(b))
    if not keys:
        return 0.0
    n = len(keys)
    ca = Counter(a[k] for k in keys)
    cb = Counter(b[k] for k in keys)
    joint = Counter((a[k], b[k]) for k in keys)
    mi = 0.0
    for (x, y), c in joint.items():
        pxy = c / n
        px = ca[x] / n
        py = cb[y] / n
        mi += pxy * math.log(pxy / (px * py))
    ha = -sum((c / n) * math.log(c / n) for c in ca.values())
    hb = -sum((c / n) * math.log(c / n) for c in cb.values())
    if ha == 0 and hb == 0:
        return 1.0
    if ha == 0 or hb == 0:
        return 0.0
    return mi / math.sqrt(ha * hb)
