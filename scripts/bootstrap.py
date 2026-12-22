#!/usr/bin/env python3
"""Stage a new copy of the illustrated-street template using an existing release."""
import argparse, shutil, zipfile
from pathlib import Path, PurePosixPath
p=argparse.ArgumentParser()
p.add_argument('--archive',type=Path,required=True)
p.add_argument('--destination',type=Path,required=True)
args=p.parse_args()
skill=Path(__file__).resolve().parents[1]
dst=args.destination.resolve()
required=['source/facades_atlas.png','source/facades_extra_atlas.png','source/surfaces_atlas.png','source/foliage_atlas.png','source/canopy.png','assets/textures/sky.png','assets/rue_sky.glb']
optional=['source/surfaces_organic_atlas.png','references/CONCEPTO_calle_aprobado.png','references/CONCEPTO_plaza_aprobado.png']
if dst.exists() and any(dst.iterdir()):p.error('Destination is not empty')
with zipfile.ZipFile(args.archive) as z:
    names=z.namelist()
    chosen={}
    for rel in required+optional:
        matches=[n for n in names if n==rel or n.endswith('/'+rel)]
        if len(matches)==1:
            if z.getinfo(matches[0]).file_size>100_000_000:raise ValueError(f'Unexpected asset size: {rel}')
            chosen[rel]=matches[0]
        elif rel in required or len(matches)>1:raise ValueError(f'Missing or ambiguous: {rel}')
    dst.mkdir(parents=True,exist_ok=True)
    for rel,n in chosen.items():
        dest=dst/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        with z.open(n) as src,dest.open('wb') as out:shutil.copyfileobj(src,out)
for name in ['build_street.py','prepare_glb.py','validate.py','render_export.py','check_scene.py']:
    shutil.copy2(skill/'scripts'/name,dst/'source'/name)
shutil.copy2(skill/'assets/scene.json',dst/'source/scene.json')
shutil.copytree(skill/'assets/demo',dst/'demo')
print(dst)
