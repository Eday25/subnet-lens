import argparse, json, random
from .core import Miner, simulate

def demo_miners(seed=7, n=24):
    r = random.Random(seed); out = []
    for i in range(n):
        out.append(Miner(i, round(r.betavariate(2, 2), 3), r.uniform(40, 400),
                         round(r.uniform(0.7, 1.0), 3), f"coldkey-{i//6}"))
    # inject a Sybil cluster + a weight copier so flags are visible in the demo
    for j in range(4):
        out.append(Miner(100 + j, 0.9, 60, 1.0, "sybil-owner"))
    out.append(Miner(200, 0.1, 45, 1.0, "copier"))
    return out

def main():
    p = argparse.ArgumentParser(prog="subnet-lens")
    p.add_argument("--pool", type=float, default=1000.0)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args()
    rep = simulate(demo_miners(a.seed), pool=a.pool)
    top = sorted(rep.emissions.items(), key=lambda kv: -kv[1])[:10]
    print(json.dumps({"pool": a.pool, "gini": round(rep.gini, 4),
                      "top_emissions": {str(k): round(v, 3) for k, v in top},
                      "flags": rep.flags}, indent=2))

if __name__ == "__main__":
    main()
