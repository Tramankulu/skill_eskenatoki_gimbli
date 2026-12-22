# Configurable scenery

Use source/scene.json with the v0.5 generator. All prop positions use Blender coordinates (X east, Y north, Z up), meters. Angles on sprite cards are radians; house rotations are degrees (multiples of 90). Props keys accept lists of numeric arrays:

| Key | Format | Collision |
|---|---|---|
| barrels | [x,y] | yes |
| planters | [x,y,scale], or [x,y] | yes |
| trees | [x,y,scale] | trunk |
| canopy_cards | [x,y,z,width,height,angle] | no |
| crates | [x,y,width,depth,height] | yes |
| rubble_piles | [x,y,width,depth,height] | conservative footprint |
| ivy_cards | [x,y,z,width,height,angle] | no |
| dapple_patches | [x,y,radius_x,radius_y] | no, painted ground mesh |

House side_finish is limestone or plaster; ivy=true adds hanging plant cards. The optional organic 2×2 material atlas has top-left cobble, top-right plaster, bottom-left limestone, bottom-right earth. Without it, the generator falls back to the existing v0.4 atlas. Keep material seams under trim or break them with paint/vegetation. Use restrained clutter along street edges; compare silhouettes from two directions. Large rubble uses irregular flat-topped stone blocks, not sharp pyramids.

Run check_scene.py for quick structural validation (IDs, dimensions, allowed rotations, texture availability, entrance calibration and point bounds). This is separate from connectivity checks and cannot detect visual clipping. Geometry still has template-specific curb, church, street shadow and courtyard props; those sections need editing for a new layout. No arbitrary slope or multi-level simulation yet.
