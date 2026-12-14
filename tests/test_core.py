import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from subnet_lens.core import Miner, simulate, gini
from subnet_lens.cli import demo_miners

def test_weights_sum_to_one():
    r = simulate(demo_miners()); assert abs(sum(r.weights.values()) - 1) < 1e-6
def test_emissions_sum_to_pool():
    r = simulate(demo_miners(), pool=500); assert abs(sum(r.emissions.values()) - 500) < 1e-6
def test_share_cap():
    r = simulate([Miner(0, 1.0, 40, 1.0)] + [Miner(i, 0.01, 900, 0.5) for i in range(1, 9)])
    assert max(r.weights.values()) <= 0.250001
def test_sybil_flagged():
    assert any("sybil" in f for f in simulate(demo_miners()).flags)
def test_empty():
    assert simulate([]).flags == ["empty subnet"]
def test_gini_bounds():
    assert gini([1, 1, 1]) == 0 and 0 < gini([0.01, 1, 10]) < 1
def test_better_quality_earns_more():
    r = simulate([Miner(0, 0.9), Miner(1, 0.2)])
    assert r.emissions[0] > r.emissions[1]
