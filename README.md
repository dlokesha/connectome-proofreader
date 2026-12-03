# Connectome Proofreader

An agentic proofreading assistant for electron microscopy connectomics.

Automated neuron segmentation makes two kinds of mistakes. **Merge errors** fuse two neurons into one object. **Split errors** cut one neuron into several pieces. Fixing these by hand is the main bottleneck in building connectomes. This project tries to shrink that bottleneck with a three stage loop:

1. **Detect.** A vision model scans segmentation and flags locations that look like errors.
2. **Reason.** An agent pulls the 3D mesh and skeleton around each flag, inspects morphology, and proposes a concrete fix (a split plane or a merge partner).
3. **Confirm.** A human reviews the proposal and accepts, rejects, or edits it. Every decision is logged as training signal.

## Data

| Dataset | What it is | Access |
|---|---|---|
| MICrONS (minnie65) | Cubic millimeter of mouse visual cortex, EM plus functional imaging | `caveclient`, `cloud-volume` |
| H01 | Human temporal cortex fragment, about 57,000 cells and 150 million synapses | `cloud-volume`, Neuroglancer |

See [`docs/data.md`](docs/data.md) for setup and auth.

## Repo layout

```
src/proofreader/
  data/      loaders for MICrONS and H01 (meshes, skeletons, edit history)
  detect/    error detection models and candidate generation
  agent/     agent loop, tools, and fix proposals
  review/    human in the loop review interface
  eval/      metrics against ground truth proofreading edits
configs/     experiment configs
scripts/     entry points
notebooks/   exploration
tests/
docs/        roadmap, data notes, design decisions
```

## Quickstart

```bash
git clone https://github.com/<your-username>/connectome-proofreader.git
cd connectome-proofreader
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Status

Early setup. See [`docs/roadmap.md`](docs/roadmap.md).

## License

MIT
