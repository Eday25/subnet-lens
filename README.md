# SubnetLens — Bittensor incentive simulator & anomaly detector

Track 2 (Developer Tools & Infrastructure) entry for the 2026 Bittensor
Global Hackathon. Built during the hackathon window; no pre-existing code.

Subnet owners tune incentive mechanisms blind: a scoring change that looks
fair on paper can concentrate emissions, reward weight-copying, or let one
coldkey farm a subnet through Sybil UIDs. SubnetLens simulates a full
validator scoring round locally — quality × latency × uptime scoring,
sigma clipping, per-miner share caps with redistribution — and flags
Sybil clusters, weight-copying suspects, and low-uptime earners before
anything touches testnet.

## Run
```bash
python3 -m subnet_lens.cli --pool 1000 --seed 7
python3 -m pytest tests/ -q   # or: python3 -m unittest discover tests
```
Pure Python 3 stdlib, no dependencies, deterministic seeds.

## What it checks
- Emission concentration (Gini) after clipping + share caps
- Sybil clusters: ≥3 UIDs, one owner, >20% combined share
- Weight-copying suspects: high weight, low measured quality
- Low-uptime earners still capturing emissions

## Roadmap
Live metagraph ingestion (bittensor SDK), per-validator weight-copying
correlation, dashboard export. MIT licensed.
