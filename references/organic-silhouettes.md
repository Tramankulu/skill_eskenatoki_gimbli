# Organic silhouette and painted surfaces

Set `organic_silhouettes: true` in scene.json for the v0.8 art pass. The flag requires `source/surfaces_ink_atlas.png`. Older configurations without it use the previous geometry and textures.

Use a 2×2 square atlas of original orthographic ink-and-gouache materials, no gaps: TL slate, TR limestone, BL cobblestones, BR timber. Keep details broad and flat, fine dark warm lines, subtle colour variation, no baked directional cast shadows. Preserve source images; UV crop and tint happen during GLB generation. The ground and painted shadows use the same world UV scale to prevent discontinuous stones at shadow boundaries (1.65 m per repeat). Avoid obvious seam artifacts when producing textures.

The reusable `organic_module.py` emits roof strips sharing control points, slightly bowed roof sections, irregular dark eaves and segmented ridges. Damaged houses omit roof panels and expose rafters; their upper facade uses a jagged UV-mapped opening, masonry thickness and dark backing. Keep the solid ground-floor collider because these are not enterable ruins. Do not mark an open house as damaged without redesigning interiors and collision.

Trees have bent tapered trunks, visible roots and additional non-coplanar painted canopy layers. All features are actual world geometry, not a screen overlay. Roof silhouette variation uses a stable hash of seed and house ID rather than Python's process-dependent hash. Keep the playable collider independent of roof detail; avoid introducing low visual obstacles in traversable routes. Review roof profiles in overview and first-person renders. The visual triangle count rises; do not infer FPS performance without runtime measurement.

For vertical traversal, implement gravity, stair/ramp collision and height-aware validation before extending the demonstration; existing AABB/controller and occupancy grid are flat-ground only.
