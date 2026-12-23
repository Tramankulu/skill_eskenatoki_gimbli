#!/usr/bin/env python3
"""Stage a new illustrated-street project from a release ZIP or source folder."""
import argparse, shutil, zipfile
from pathlib import Path
p=argparse.ArgumentParser()
src=p.add_mutually_exclusive_group(required=True)
src.add_argument('--archive',type=Path)
src.add_argument('--assets-dir',type=Path,help='Existing scene root containing source/ and assets/')
p.add_argument('--destination',type=Path,required=True)
p.add_argument('--config',type=Path,help='Use a prior or custom scene.json instead of the current template')
args=p.parse_args()
skill=Path(__file__).resolve().parents[1]
dst=args.destination.resolve()
required=['source/facades_atlas.png','source/facades_extra_atlas.png','source/surfaces_atlas.png','source/foliage_atlas.png','source/canopy.png','assets/textures/sky.png','assets/rue_sky.glb']
optional=['source/cobbles_wide.png','source/facades_garden_atlas.png','source/facades_lane_atlas.png','source/loft_atlas.png','source/surfaces_ink_atlas.png','source/facades_plaza_atlas.png','source/surfaces_organic_atlas.png','source/interior_atlas.png','references/CONCEPTO_calle_aprobado.png','references/CONCEPTO_plaza_aprobado.png']
if dst.exists() and any(dst.iterdir()):p.error('Destination is not empty')
config=(args.config or skill/'assets/scene.json').resolve()
import json
cfg=json.loads(config.read_text())
if any(h.get('interior','basic')!='basic' for h in cfg['houses']):
    required.append('source/interior_atlas.png');optional.remove('source/interior_atlas.png')
if any(h['art']>=8 for h in cfg['houses']):
    required.append('source/facades_plaza_atlas.png');optional.remove('source/facades_plaza_atlas.png')
if cfg.get('organic_silhouettes',False):
    required.append('source/surfaces_ink_atlas.png');optional.remove('source/surfaces_ink_atlas.png')
if any(h.get('upper_floor',False) for h in cfg['houses']):
    required.append('source/loft_atlas.png');optional.remove('source/loft_atlas.png')
if any(h['art']>=12 for h in cfg['houses']):
    required.append('source/facades_lane_atlas.png');optional.remove('source/facades_lane_atlas.png')
if any(h['art']>=16 for h in cfg['houses']) or cfg.get('props',{}).get('ruins'):
    required.append('source/facades_garden_atlas.png');optional.remove('source/facades_garden_atlas.png')
if cfg.get('painted_art'):
    required.append('source/cobbles_wide.png');optional.remove('source/cobbles_wide.png')
if args.archive:
    with zipfile.ZipFile(args.archive) as z:
        names=z.namelist();chosen={}
        for rel in required+optional:
            matches=[n for n in names if n==rel or n.endswith('/'+rel)]
            if len(matches)==1:
                if z.getinfo(matches[0]).file_size>100_000_000:raise ValueError(f'Unexpected asset size: {rel}')
                chosen[rel]=matches[0]
            elif rel in required or len(matches)>1:raise ValueError(f'Missing or ambiguous: {rel}')
        dst.mkdir(parents=True,exist_ok=True)
        for rel,n in chosen.items():
            dest=dst/rel;dest.parent.mkdir(parents=True,exist_ok=True)
            with z.open(n) as f,dest.open('wb') as out:shutil.copyfileobj(f,out)
else:
    source=args.assets_dir.resolve()
    for rel in required:
        if not (source/rel).is_file():raise ValueError(f'Missing: {rel}')
    for rel in required+optional:
        f=source/rel
        if f.is_file():
            if f.stat().st_size>100_000_000:raise ValueError(f'Unexpected asset size: {rel}')
            dest=dst/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
for name in ['build_street.py','interior_module.py','plaza_module.py','organic_module.py','loft_module.py','arch_module.py','expand_district.py','expand_loop.py','ruin_module.py','painted_details.py','compare_playability.py','ink_module.py','test_ink.py','prepare_glb.py','validate.py','render_export.py','check_scene.py']:
    shutil.copy2(skill/'scripts'/name,dst/'source'/name)
shutil.copy2(config,dst/'source/scene.json')
shutil.copytree(skill/'assets/demo',dst/'demo')
print(dst)
