import numpy as np
from mycelium_ai.simulator import SimulationConfig, branching_edges, run_simulation


def test_branching_network_has_tree_edge_count():
    assert len(branching_edges(12)) == 11


def test_output_shapes_and_finite_values():
    times, voltage, chemical = run_simulation(SimulationConfig(nodes=10, steps=40))
    assert times.shape == (40,)
    assert voltage.shape == (40, 10)
    assert chemical.shape == (40, 10)
    assert np.isfinite(voltage).all()
    assert np.isfinite(chemical).all()
    assert (chemical >= 0).all()


def test_run_is_reproducible():
    cfg = SimulationConfig(nodes=8, steps=50, seed=11)
    a = run_simulation(cfg)
    b = run_simulation(cfg)
    assert np.array_equal(a[1], b[1])
    assert np.array_equal(a[2], b[2])
