# Selective traditional-animation linework
Optional scene.json `linework` enables the v1.3 pass:
```json
{"crease_degrees":58,"min_edge_m":0.24,"structure_radius_m":0.020,"detail_radius_m":0.013,"foliage_rim_px":3,"foliage_strength":0.65,"max_edges":1600}
```
- The module welds original polygon edges at 0.1 mm resolution across material buckets. Selects creases above the configured angle and selected open roof, fabric and ruin edges. Does not operate on tessellated triangles, so coplanar triangulation diagonals are excluded. It deliberately omits ground, transparent foliage cards and texture-only seams; it is not a full screen silhouette detector.
- Selects structural and detail edges separately under a deterministic budget; larger edges prioritized. For important object rims call ink_path with the actual geometric positions (planter and barrel rings, fountain rim, arch arcs); these segments are counted separately from the automatic budget.
- Strokes are two crossed double-sided ribbons with independently seeded variable thickness and slight offset at long midpoints. They share two warm/cool unlit ink materials, export as geometry, and work without a postprocessing shader. Their apparent thickness depends on viewing distance and angle; outlines at grazing angles can be partly hidden by the surface. Avoid thick black borders on every stone.
- Existing leaf/canopy alpha textures receive a short dark **inner** RGB rim near the alpha threshold; alpha is unchanged. Radius should be small relative to texture size. Source illustrations are retained.
- No line geometry enters the collision mesh. Use compare_playability.py with both validation files for visual-only releases. Run `python3 scripts/test_ink.py` for crease, budget, foliage-alpha and crossed-ribbon tests. Inspect same-camera views of original and updated GLBs; use detail views to judge strokes.
- No claim of dynamic outlines, animated vegetation, or measured runtime FPS. Keep the outline mode optional for compatibility with older configurations.
- Run Blender using --python-exit-code 1 before -P so script failures stop the pipeline; do not validate or render stale exports.
