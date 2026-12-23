# Painted lighting and visual-only regression
The optional scene.json field `painted_art` enables the v1.2 look. The default remains the previous behavior when it is absent.
`{"shadow_direction":[-0.58,-0.48],"cobble_scale":3.8,"rear_shutters":["plaza_north_inn"]}`
- Source `cobbles_wide.png`: square original orthographic diffuse image of many small varied stones, no perspective or cast shadows. UV scale is the width in metres of one repetition; inspect for repeated seams and oversized stones in an FPS render. A single shared world UV applies to sun, shade and contact, so stones continue underneath shadow contours. The GLB is unlit.
- `shadow_direction`: ground-plane offset per metre of building height, Blender XY. The module projects approximate roof eaves and ridges; hulls are dressed with small irregular ink-like silhouette edges, clipped to permitted floor rectangles, and placed above the road and below interior floors. Contact bands and layered leaf silhouettes are world geometry. Static visual approximation, not physical raytracing or dynamic lighting. Disable legacy street shadow bands in this mode while preserving RNG draws; existing lane strips and other local artwork are retained.
- `rear_shutters`: list of existing building IDs; shallow decorative shutter, window and sill geometry at the closed rear wall, not real openings. Ruin rubble meshes use jagged fractured faces rather than boxes, preserving the original conservative collision boxes.
- For a visual-only pass, compare the released JSON and offline validation files before accepting a new release:
```bash
python3 scripts/compare_playability.py /old/assets/rue_des_tilleuls.json /new/assets/rue_des_tilleuls.json --old-validation /old/validation.json --new-validation /new/validation.json
```
This deliberately requires identical collider lists, spawns, checkpoints, walk surfaces and traversal metrics. Do not apply it to a deliberate layout change. Test the exported GLB from the same camera positions. A green check isn't proof of runtime performance. Wind animation is not implemented here.
