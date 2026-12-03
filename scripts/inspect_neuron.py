"""Phase 0 smoke test: load one MICrONS neuron and print what we have.

Usage: python scripts/inspect_neuron.py <root_id>
"""

import sys

from proofreader.data import microns


def main(root_id: int) -> None:
    edits = microns.edit_history(root_id)
    print(f"root {root_id}: {len(edits)} proofreading edits")
    print(edits.head())
    m = microns.mesh(root_id)
    print(f"mesh: {len(m.vertices)} vertices")


if __name__ == "__main__":
    main(int(sys.argv[1]))
