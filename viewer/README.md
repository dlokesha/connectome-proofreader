# Neuron explorer

[Download the standalone viewer](https://github.com/dlokesha/connectome-proofreader/raw/refs/heads/main/viewer/Neuron-3D.html) and open the saved HTML in a WebGL 2 browser. Everything needed to render it is embedded.

![Cell body close-up](preview.png)

Drag to orbit, scroll to zoom, right-drag to pan. Use **Fit view** to see the full neuron or **Cell body** to return. Switch between mesh and skeleton, toggle historical edit markers and try wireframe or orthographic projection.

## Data and limitations

The full view uses the final segmentation of mouse V1 neuron 864691135441799752 from minnie65_public v1300. Surface geometry was obtained with proofreader.data.microns.mesh. For display we clustered vertices on a 24 nm grid, removed collapsed triangles, and simplified 11,787,332 triangles to 997,782 with meshoptimizer. This display copy can lose fine details. Marker size is illustrative. Positions are in micrometres relative to the cell body, with Y and Z flipped for viewing.

The three validation cases use historical level-2 graphs with illustrative edge radii. They show localization given a known pair. The white reference and pink prediction belong to each pre-repair window, independently of the full neuron.

Data from the [MICrONS Consortium](https://www.microns-explorer.org/), [Functional connectomics spanning multiple areas of mouse visual cortex](https://doi.org/10.1038/s41586-025-08790-w), Nature (2025).

## Rebuild

Run `npm ci` and `npm run build` in this directory. The build bundles the supplied compressed surface, skeleton and example graphs with Three.js and meshoptimizer. No CAVE credentials are required.
