"""Phase 1: build the labeled edit dataset from well-proofread MICrONS neurons.

Usage: python scripts/build_edit_dataset.py [--limit N] [--workers 4]

Writes data/neurons_v<version>.parquet and data/edits_v<version>.parquet. Each neuron is
cached in data/cache/edits_v<version>/, so if it stops, run it again to resume.
"""

import argparse
import logging
from pathlib import Path

from proofreader.data import edit_dataset, microns


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--limit", type=int, help="only the first N neurons, for a quick test")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out", type=Path, default=Path("data"))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    for noisy in ("urllib3", "caveclient", "root"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    logging.getLogger("proofreader").setLevel(logging.INFO)

    v = microns.VERSION
    neurons = edit_dataset.select_neurons()
    neurons["split"] = edit_dataset.assign_split(neurons)
    if args.limit:
        neurons = neurons.head(args.limit)
    print(f"{len(neurons)} neurons: {neurons['split'].value_counts().to_dict()}")

    examples, failed = edit_dataset.build(
        neurons, args.out / "cache" / f"edits_v{v}", workers=args.workers
    )
    args.out.mkdir(exist_ok=True)
    neurons.to_parquet(args.out / f"neurons_v{v}.parquet")
    examples.to_parquet(args.out / f"edits_v{v}.parquet")

    print(f"{len(examples)} edits from {examples['neuron_root_id'].nunique()} neurons")
    print(examples.groupby(["split", "error_type"]).size().unstack(fill_value=0))
    print(f"near duplicates: {int(examples['near_duplicate'].sum())}")
    for root, err in failed:
        print(f"failed {root}: {err}")


if __name__ == "__main__":
    main()
