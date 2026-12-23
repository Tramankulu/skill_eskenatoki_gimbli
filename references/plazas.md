# Connected squares and public-space props

The v0.7 Rue des Tilleuls template is an original L-shaped street and market square, not a reconstruction of a commercial map.

- `floor_regions`: list of axis-aligned `[xmin,ymin,xmax,ymax]` rectangles in Blender metres. Their union is the valid ground (fallback: bounds_xy). Avoid overlapping visual floor faces; shared edges are fine. Keep boundary boxes continuous around accessible edges and avoid walls across connections.
- `facades_plaza_atlas.png`: four painted orthographic facade designs in a 2×2 grid, indices 8–11 in row-major order. Closed facade doors are solid. Open doors are currently calibrated only for index 0.
- `props.fountains`: `[x,y,scale]`. Masonry rim, static painted water and ripple strips, central column, conservative square collider.
- `props.benches`, `props.market_stalls`: `[x,y,rotation_degrees,scale]`. Rotation multiples of 90°, scale positive. Market stalls have painted awnings, counter and collidable posts; benches have collidable seats and legs. Keep sufficient passage clearance.
- `overview`: optional `{pos:[x,y,z],target:[x,y,z],scale:meters}` orthographic camera for separate layout review. Standard cameras retain first-person framing.

Export metadata transforms each floor rectangle into game X/Z as `[xmin,-ymax,xmax,-ymin]`. The example Macroquad controller checks the player center and four radius samples. Offline validation tests the same floor mask, connected spawns, named checkpoints, accessible room entrances and centers, and reports approximate reachable area at 10 cm resolution plus reachable cells outside the floor (must be zero).

This is flat-ground validation, not a physical engine test. Water is static; no stairs, navigation AI, or dynamic furniture. Street-specific decorative elements and boundaries still need manual adjustment when changing the layout.
