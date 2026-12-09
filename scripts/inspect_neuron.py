"""Phase 0 smoke test: load one MICrONS neuron, check alignment, and plot it.

Usage: python scripts/inspect_neuron.py <root_id>
"""

import sys
from pathlib import Path

import numpy as np

from proofreader.data import microns
from proofreader.data.align import distance_to_nearest
from proofreader.viz import XYZ, plot_neuron


def report_alignment(name: str, points_nm: np.ndarray, skeleton_nm: np.ndarray) -> None:
    points_nm = points_nm[np.isfinite(points_nm).all(axis=1)]
    if len(points_nm) == 0:
        print(f"  {name}: none")
        return
    median, p95 = np.percentile(distance_to_nearest(points_nm, skeleton_nm), [50, 95]) / 1000
    print(f"  {name}: median {median:.2f} um, 95% within {p95:.2f} um")


def main(root_id: int) -> None:
    print(f"root {root_id}, {microns.DATASTACK} v{microns.VERSION}")
    edits = microns.edit_sites(root_id)
    print(f"edits: {len(edits)} {edits['error_type'].value_counts().to_dict()} (errors fixed)")
    syn = microns.synapses(root_id)
    print(f"synapses: {syn['direction'].value_counts().to_dict()}")
    skel = microns.skeleton(root_id)
    print(f"skeleton: {len(skel['vertices'])} vertices")
    mesh = microns.mesh(root_id)
    print(f"mesh: {len(mesh.vertices)} vertices")

    print("distance to skeleton:")
    report_alignment("synapses", syn[XYZ].to_numpy(float), skel["vertices"])
    report_alignment("edits", edits[XYZ].to_numpy(float), skel["vertices"])

    out = Path("outputs") / f"neuron_{root_id}.png"
    out.parent.mkdir(exist_ok=True)
    plot_neuron(mesh.vertices, skel, syn, edits, title=f"MICrONS neuron {root_id}").savefig(
        out, dpi=150
    )
    print(f"saved {out}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(int(sys.argv[1]))
