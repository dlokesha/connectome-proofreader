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

## H01

Public precomputed volumes on Google Cloud Storage, readable with `cloud-volume`. There is no public edit history at the scale of MICrONS, so H01 is best used as a transfer test rather than a training source.

## Local cache

Downloaded data goes in `data/`, which is gitignored. Never commit tokens.
