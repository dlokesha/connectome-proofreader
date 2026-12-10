# Roadmap

## Phase 0: Setup
- [x] Repo, environment, CI
- [x] CAVE account and token for MICrONS
- [x] Load one neuron end to end: mesh, skeleton, synapses, edit history (`notebooks/00_one_neuron.ipynb`)

## Phase 1: Ground truth from edit history
- [x] Pull proofreading edits (merges and splits) from the MICrONS chunkedgraph
- [x] Turn each edit into a labeled example: location, error type, before and after (`scripts/build_edit_dataset.py`)
- [x] Build train, validation, and test splits by 100 µm blocks of cortex, not by random sampling
- [ ] Load the shape of a neuron as it was before an edit. The skeleton service timed out on pre-edit roots, so Phase 2 needs another route (meshes or the L2 cache)
- [ ] Define "no error" examples: unedited stretches of thoroughly proofread axon

## Phase 2: Detection
- [ ] Baseline: heuristic flags from skeleton geometry (abrupt terminations, impossible branch angles, axon and dendrite mixing)
- [ ] Learned detector on local mesh or skeleton patches
- [ ] Metric: recall of true error sites at a fixed number of flags per neuron

## Phase 3: Agent
- [ ] Tool set: fetch mesh, fetch skeleton, query nearby segments, render views, propose split, propose merge
- [ ] Agent loop that turns a flag into a structured fix proposal with reasoning
- [ ] Metric: fraction of proposals that match the real human edit

## Phase 4: Human in the loop
- [ ] Review UI (Neuroglancer link plus accept, reject, edit)
- [ ] Log every decision; measure time per fix versus manual proofreading

## Phase 5: Write up
- [ ] Ablations: detector only, agent only, full loop
- [ ] Generalize from mouse (MICrONS) to human (H01)
