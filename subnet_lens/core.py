"""Core incentive simulation.

Models a validator scoring miners, normalising weights, clipping outliers,
and detecting collusion / weight-copying / Sybil clusters before emissions
are distributed. Pure stdlib, deterministic, no network.
"""
from __future__ import annotations
import math, statistics
from dataclasses import dataclass, field

@dataclass
class Miner:
    uid: int
    quality: float          # true task quality 0..1
    latency_ms: float = 100.0
    uptime: float = 1.0     # 0..1
    owner: str = ""         # coldkey label, for Sybil detection

@dataclass
class Report:
    weights: dict[int, float]
    emissions: dict[int, float]
    flags: list[str] = field(default_factory=list)
    gini: float = 0.0

def _clip(xs, lo, hi): return [min(hi, max(lo, x)) for x in xs]

def score(m: Miner) -> float:
    lat = 1.0 / (1.0 + max(0.0, m.latency_ms - 50.0) / 500.0)
    return max(0.0, m.quality) * lat * min(1.0, max(0.0, m.uptime))

def gini(values):
    xs = sorted(v for v in values if v > 0)
    if not xs: return 0.0
    n, total = len(xs), sum(xs)
    return (2 * sum((i + 1) * x for i, x in enumerate(xs))) / (n * total) - (n + 1) / n

def simulate(miners, pool=1.0, clip_sigma=2.5, max_share=0.25):
    if not miners: return Report({}, {}, ["empty subnet"])
    raw = {m.uid: score(m) for m in miners}
    vals = list(raw.values())
    mu, sd = statistics.mean(vals), (statistics.pstdev(vals) or 1e-9)
    clipped = dict(zip(raw, _clip(vals, mu - clip_sigma * sd, mu + clip_sigma * sd)))
    total = sum(clipped.values()) or 1e-9
    weights = {u: v / total for u, v in clipped.items()}
    max_share = max(max_share, 1.0 / len(miners))
    # cap single-miner share, redistribute excess proportionally (one pass x3)
    for _ in range(3):
        excess = sum(max(0.0, w - max_share) for w in weights.values())
        if excess <= 1e-12: break
        under = {u: w for u, w in weights.items() if w < max_share}
        ut = sum(under.values()) or 1e-9
        weights = {u: (max_share if w >= max_share else w + excess * w / ut)
                   for u, w in weights.items()}
    flags = []
    owners = {}
    for m in miners:
        if m.owner: owners.setdefault(m.owner, []).append(m.uid)
    for owner, uids in owners.items():
        share = sum(weights[u] for u in uids)
        if len(uids) >= 3 and share > 0.20:
            flags.append(f"sybil-cluster owner={owner} uids={uids} share={share:.2%}")
    for m in miners:
        if weights[m.uid] > 0.15 and m.quality < 0.3:
            flags.append(f"weight-copying suspect uid={m.uid} weight={weights[m.uid]:.2%} quality={m.quality}")
        if m.uptime < 0.5 and weights[m.uid] > 0.05:
            flags.append(f"low-uptime earner uid={m.uid} uptime={m.uptime}")
    return Report(weights, {u: w * pool for u, w in weights.items()}, flags, gini(list(weights.values())))
