# Neuron anatomy and Spelunker

[Download the standalone Three.js viewer](https://github.com/dlokesha/connectome-proofreader/raw/refs/heads/main/viewer/anatomy/Neuron-Anatomy.html) and open the saved file in a WebGL 2 browser. The [Phase 0 notebook](../../notebooks/00_understanding_a_neuron.ipynb) explains the microscopy, skeleton, mesh, synapses and proofreading history for this same neuron.

1. Start with **Soma**, **Axon** or **Dendrite** to explore a labeled skeleton landmark. Choose **Whole neuron** for context.
2. Click a colored surface to select a point, or choose **Your marker** to revisit the original annotation at (233442, 199230, 23689).
3. Select **Inspect in Spelunker**. A new tab opens at the selected point with an orange annotation. Spelunker needs internet access and may prompt for CAVE sign-in. The views do not continuously synchronize.

The mesh uses MICrONS v1300 root `864691135699487522`. The display copy reduces 12,447,472 triangles to 997,476. Colors approximate anatomical regions using nearest skeleton labels. Landmark coordinates can lie inside the cell. Clicking a surface instead selects the intersection with the simplified mesh. Coordinates convert back to the Spelunker grid of 4 × 4 × 40 nm. Check the microscopy before interpreting a potential error.

Data from the [MICrONS Consortium](https://www.microns-explorer.org/), [Functional connectomics spanning multiple areas of mouse visual cortex](https://doi.org/10.1038/s41586-025-08790-w), Nature (2025).

To rebuild from the included geometry, run `npm ci` in the parent viewer directory, then run `node build.mjs` inside this directory.
