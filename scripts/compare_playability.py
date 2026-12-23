#!/usr/bin/env python3
"""Fail an artistic-only update if collision or traversal metadata changes."""
import argparse,json
from pathlib import Path
KEYS=('axis','units','colliders','walk_surfaces','spawns','checkpoints','floor_regions','player_radius','camera_eye_height')
METRICS=('checkpoints_connected','rooms_connected','route_checks','controller_path_replays','reachable_height_levels','walkable_area_m2','outside_floor_cells_reached')
def compare(old,new):
    a=json.loads(old.read_text());b=json.loads(new.read_text())
    changed=[k for k in KEYS if k not in a or k not in b or a[k]!=b[k]]
    if changed:raise ValueError('Physics/traversal fields changed: '+', '.join(changed))
    return {k:True for k in KEYS}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('--old-validation',type=Path);p.add_argument('--new-validation',type=Path);a=p.parse_args()
    result=compare(a.old,a.new)
    if a.old_validation or a.new_validation:
        if not (a.old_validation and a.new_validation):p.error('Pass both validation files')
        old=json.loads(a.old_validation.read_text());new=json.loads(a.new_validation.read_text());changed=[k for k in METRICS if k not in old or k not in new or old[k]!=new[k]]
        if changed:raise ValueError('Traversal validation changed: '+', '.join(changed))
        result['offline_metrics']=True
    print(json.dumps(result,indent=2))
