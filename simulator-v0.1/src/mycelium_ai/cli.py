from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
from .simulator import SimulationConfig, run_simulation


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the synthetic Mycelium–AI network simulator.")
    parser.add_argument("--nodes", type=int, default=48)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--output", type=Path, default=Path("outputs/demo"))
    args = parser.parse_args()
    config = SimulationConfig(nodes=args.nodes, steps=args.steps, seed=args.seed)
    times, voltage, chemical = run_simulation(config)
    args.output.mkdir(parents=True, exist_ok=True)
    csv_path = args.output / "signals.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["step", "time", "node", "electrical_state", "chemical_concentration"])
        for step, time in enumerate(times):
            for node in range(config.nodes):
                writer.writerow([step, f"{time:.6f}", node, f"{voltage[step, node]:.9g}", f"{chemical[step, node]:.9g}"])
    metadata = config.metadata() | {
        "model": "synthetic graph-coupled excitable-medium + chemical diffusion-decay",
        "units": "dimensionless; not calibrated to biological measurements",
        "randomness": "seeded initial perturbation only",
    }
    (args.output / "run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Wrote {csv_path} and run_metadata.json")


if __name__ == "__main__":
    main()
