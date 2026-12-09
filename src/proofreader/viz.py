"""Plots for looking at one neuron. Needs the "viz" extra (matplotlib)."""

from __future__ import annotations

import numpy as np

XYZ = ["x_nm", "y_nm", "z_nm"]


def plot_neuron(mesh_vertices, skeleton, synapses, edits, title="", max_points=20000):
    """Show mesh, skeleton, synapses and past edits side by side. Positions in nm, axes in um."""
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    skel = np.asarray(skeleton["vertices"], dtype=float) / 1000
    edges = np.asarray(skeleton["edges"], dtype=int)
    verts = np.asarray(mesh_vertices, dtype=float) / 1000
    if len(verts) > max_points:
        verts = verts[np.random.default_rng(0).choice(len(verts), max_points, replace=False)]

    fig, axes = plt.subplots(1, 4, figsize=(18, 6), sharex=True, sharey=True)
    below = {"loc": "upper center", "bbox_to_anchor": (0.5, -0.16), "ncol": 2, "frameon": False}
    axes[0].scatter(verts[:, 0], verts[:, 1], s=0.2, color="#0a7772", rasterized=True)
    axes[0].set_title("Mesh")

    for ax, name in zip(axes[1:], ("Skeleton", "Synapses", "Past edits"), strict=True):
        color = "#0a7772" if name == "Skeleton" else "#b8c4cc"
        ax.add_collection(LineCollection(skel[edges][:, :, :2], colors=color, linewidths=0.8))
        ax.set_title(name)

    for direction, color in (("input", "#2f6db0"), ("output", "#b02f68")):
        pts = synapses.loc[synapses["direction"] == direction, XYZ].to_numpy(float) / 1000
        axes[2].scatter(pts[:, 0], pts[:, 1], s=3, color=color, label=f"{direction} ({len(pts)})")
    axes[2].legend(**below, markerscale=3)

    for error, color, marker in (("split", "#a85400", "o"), ("merge", "#17212b", "X")):
        pts = edits.loc[edits["error_type"] == error, XYZ].to_numpy(float) / 1000
        label = f"{error} error fixed ({len(pts)})"
        axes[3].scatter(pts[:, 0], pts[:, 1], s=14, color=color, marker=marker, label=label)
    axes[3].legend(**below)

    for ax in axes:
        ax.set_aspect("equal")
        ax.set_xlabel("x (µm)")
    axes[0].set_ylabel("y (µm), pia at top")
    axes[0].autoscale_view()
    axes[0].invert_yaxis()  # y increases with cortical depth
    fig.suptitle(title)
    fig.tight_layout()
    return fig
