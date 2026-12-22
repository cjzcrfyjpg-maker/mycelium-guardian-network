from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable
import numpy as np


@dataclass(frozen=True)
class SimulationConfig:
    nodes: int = 48
    steps: int = 600
    dt: float = 0.05
    electrical_coupling: float = 0.18
    recovery_rate: float = 0.08
    chemical_diffusion: float = 0.12
    chemical_decay: float = 0.025
    stimulus_node: int = 0
    stimulus_start: int = 20
    stimulus_duration: int = 8
    electrical_input: float = 0.9
    chemical_input: float = 0.7
    seed: int = 7

    def validate(self) -> None:
        if self.nodes < 2 or self.steps < 1 or self.dt <= 0:
            raise ValueError("nodes must be >=2, steps >=1, and dt > 0")
        if not 0 <= self.stimulus_node < self.nodes:
            raise ValueError("stimulus_node must identify an existing node")
        for name in ("electrical_coupling", "recovery_rate", "chemical_diffusion", "chemical_decay"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be non-negative")
        if self.stimulus_start < 0 or self.stimulus_duration < 0:
            raise ValueError("stimulus timing must be non-negative")

    def metadata(self) -> dict:
        return asdict(self)


def branching_edges(nodes: int) -> list[tuple[int, int]]:
    """Create a deterministic tree-like branching network (synthetic topology)."""
    if nodes < 2:
        raise ValueError("nodes must be >= 2")
    return [((child - 1) // 2, child) for child in range(1, nodes)]


def adjacency_matrix(nodes: int, edges: Iterable[tuple[int, int]]) -> np.ndarray:
    a = np.zeros((nodes, nodes), dtype=float)
    for i, j in edges:
        a[i, j] = a[j, i] = 1.0
    return a


def run_simulation(config: SimulationConfig = SimulationConfig()) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return times, electrical states, chemical concentrations.

    Electrical state uses a graph-coupled excitable-medium toy equation with a
    slow recovery variable. Chemical concentration uses graph diffusion/decay.
    These are dimensionless illustrative dynamics, not fungal physiology.
    """
    config.validate()
    rng = np.random.default_rng(config.seed)
    adj = adjacency_matrix(config.nodes, branching_edges(config.nodes))
    degree = np.maximum(adj.sum(axis=1), 1.0)
    times = np.arange(config.steps, dtype=float) * config.dt
    voltage = np.zeros((config.steps, config.nodes), dtype=float)
    chemical = np.zeros_like(voltage)
    recovery = np.zeros(config.nodes, dtype=float)
    v = rng.normal(0.0, 0.002, config.nodes)
    c = np.zeros(config.nodes, dtype=float)
    source = config.stimulus_node

    for t in range(config.steps):
        active = config.stimulus_start <= t < config.stimulus_start + config.stimulus_duration
        input_current = np.zeros(config.nodes, dtype=float)
        input_chemical = np.zeros(config.nodes, dtype=float)
        if active:
            input_current[source] = config.electrical_input
            input_chemical[source] = config.chemical_input

        neighbor_v = (adj @ v) / degree
        dv = v - (v ** 3) / 3.0 - recovery + config.electrical_coupling * (neighbor_v - v) + input_current
        dr = config.recovery_rate * (v + 0.7 - 0.8 * recovery)
        v = v + config.dt * dv
        recovery = recovery + config.dt * dr

        neighbor_c = (adj @ c) / degree
        dc = config.chemical_diffusion * (neighbor_c - c) - config.chemical_decay * c + input_chemical
        c = np.maximum(0.0, c + config.dt * dc)

        voltage[t] = v
        chemical[t] = c

    return times, voltage, chemical
