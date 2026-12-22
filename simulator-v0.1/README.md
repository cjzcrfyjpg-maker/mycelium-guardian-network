# Mycelium–AI Interface Simulator v0.1

A reproducible, explicitly synthetic simulator for exploring signal propagation on a branching network. It is a software model, not a biological measurement and not evidence that fungi use a language.

## What v0.1 does
- Builds a deterministic branching graph.
- Simulates a simplified graph-coupled excitable electrical-like state with recovery and injected stimuli.
- Simulates a diffusing and decaying chemical-like concentration field.
- Exports node/time-step data to CSV and records model parameters in JSON.
- Keeps electrical and chemical channels separate.

## Quick start (Windows PowerShell)
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
python -m mycelium_ai --steps 600 --output outputs/demo
```

## Model limitations
The electrical channel is a simplified graph-coupled excitable-medium model, not a validated fungal electrophysiology model. The chemical channel is a graph diffusion-decay model. Parameters are dimensionless and synthetic. No species-specific physiological interpretation should be attached to the output.

## Reproducibility
The default seed and all parameters are written to `run_metadata.json`. CSV output includes `step`, `time`, `node`, `electrical_state`, and `chemical_concentration`.

## Next research gate
Before fitting this model to biological data, define a species/system, obtain raw measurements with metadata, document electrode and environmental controls, and compare model output against held-out recordings. Do not tune parameters only to visually resemble a trace.
