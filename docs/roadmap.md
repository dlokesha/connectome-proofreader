# Roadmap

## Phase 0: Setup
- [ ] Repo, environment, CI
- [ ] CAVE account and token for MICrONS
- [ ] Load one neuron end to end: mesh, skeleton, synapses, edit history

## Phase 1: Ground truth from edit history
- [ ] Pull proofreading edits (merges and splits) from the MICrONS chunkedgraph
- [ ] Turn each edit into a labeled example: location, error type, before and after
- [ ] Build train, validation, and test splits by brain region, not by random sampling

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
