# Data access

## MICrONS

1. Create a CAVE account at https://global.daf-apis.com/auth/api/v1/user/token and accept the MICrONS terms.
2. Save your token:

```python
from caveclient import CAVEclient
client = CAVEclient()
client.auth.save_token(token="YOUR_TOKEN")
```

3. Datastack name: `minnie65_public`.

Useful pieces:
- `client.chunkedgraph` for segment IDs and edit history (this is your ground truth for merges and splits)
- `client.materialize` for synapse and cell type tables
- `cloud-volume` for meshes and skeletons

## H01

Public precomputed volumes on Google Cloud Storage, readable with `cloud-volume`. There is no public edit history at the scale of MICrONS, so H01 is best used as a transfer test rather than a training source.

## Local cache

Downloaded data goes in `data/`, which is gitignored. Never commit tokens.
