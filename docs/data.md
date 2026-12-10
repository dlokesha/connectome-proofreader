# Data access

## MICrONS

1. Sign in with a Google account and accept the MICrONS terms: https://global.daf-apis.com/sticky_auth/api/v1/tos/2/accept
2. Create a token: https://global.daf-apis.com/auth/api/v1/create_token. You can only have one at a time, so making a new one disables the old one. If you already have one, find it at https://global.daf-apis.com/sticky_auth/settings/tokens instead.
3. Save it with `python scripts/save_token.py`. It goes in `~/.cloudvolume/secrets/`, outside this repo.
4. Datastack name: `minnie65_public`, pinned to version 1300. Root IDs change as neurons are edited, so always record the version with your results.

Useful pieces:
- `client.chunkedgraph` for segment IDs and edit history (this is your ground truth for merges and splits)
- `client.materialize` for synapse and cell type tables
- `cloud-volume` for meshes and skeletons

## Phase 1 edit dataset

Build it with `python scripts/build_edit_dataset.py` (add `--limit 3` for a quick test). It takes neurons whose axons were fully extended or traced across areas in `proofreading_status_and_strategy`, and caches one file per neuron in `data/cache/`, so rerunning resumes where it stopped.

`data/neurons_v1300.parquet` has one row per neuron: root ID, soma position (nm), visual area, cell type, proofreading strategy and split.

`data/edits_v1300.parquet` has one row per edit on one neuron:

| Column | Meaning |
|---|---|
| `operation_id`, `timestamp`, `user_id` | The edit, when it happened, and the proofreader's numeric ID (names are dropped) |
| `error_type` | The error the edit fixed: `split` (repaired with a merge) or `merge` (repaired with a split) |
| `x_nm`, `y_nm`, `z_nm` | Midpoint between the proofreader's two clicks |
| `before_root_ids`, `after_root_ids` | Segment IDs before and after. A model may only see the "before" state |
| `compartment`, `off_skeleton_nm`, `from_soma_nm` | Where the edit sits on the final neuron |
| `split` | `train`, `val` or `test`, decided by the neuron's soma block |
| `near_duplicate` | Same neuron and error type within 1 µm and 10 minutes of an earlier edit |
| `n_neurons_sharing` | How many selected neurons have this edit in their history |

Caveats: an edit's absence does not prove a spot is correct, and axons cross split boundaries even though somas do not.

## H01

Public precomputed volumes on Google Cloud Storage, readable with `cloud-volume`. There is no public edit history at the scale of MICrONS, so H01 is best used as a transfer test rather than a training source.

## Local cache

Downloaded data goes in `data/`, which is gitignored. Never commit tokens.
