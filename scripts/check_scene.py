#!/usr/bin/env python3
"""Fast, Blender-independent preflight for scene configuration."""
import argparse
import json
import math
import re
from pathlib import Path
from ink_module import resolve_linework

def check(config, directory):
    def require(ok, msg):
        if not ok:
            raise ValueError(msg)
    def vector(v,n,label):
        require(isinstance(v,list) and len(v)==n and all(type(x) in (int,float) and math.isfinite(x) for x in v),label)
    require(re.fullmatch(r'[a-z0-9_]+',config['slug']) is not None,'Invalid slug')
    vector(config['bounds_xy'],4,'bounds_xy must contain four finite values')
    xmin,ymin,xmax,ymax=config['bounds_xy']
    require(xmax>xmin and ymax>ymin,'Invalid bounds')
    require((xmax-xmin)*(ymax-ymin)<100_000,'Map too large for current dense-grid validation')
    regions=config.get('floor_regions',[config['bounds_xy']])
    require(regions,'At least one floor region required')
    for i,r in enumerate(regions):
        vector(r,4,f'Floor region {i}')
        require(xmin<=r[0]<r[2]<=xmax and ymin<=r[1]<r[3]<=ymax,'Invalid floor region outside bounds')
    def in_floor(x,y):return any(r[0]<=x<=r[2] and r[1]<=y<=r[3] for r in regions)
    ids=set()
    for house in config['houses']:
        ident=house['id']
        require(ident not in ids,'Duplicate house: '+ident);ids.add(ident)
        vector([house[k] for k in ('x','y','w','d','h','rot')],6,'Invalid house geometry: '+ident)
        require(min(house[k] for k in ('w','d','h'))>0,'Non-positive house size: '+ident)
        require(house['rot']%90==0,'Only axis-aligned building rotations: '+ident)
        require(type(house['art']) is int and 0<=house['art']<(19 if (directory/'facades_garden_atlas.png').exists() and (directory/'facades_lane_atlas.png').exists() and (directory/'facades_plaza_atlas.png').exists() else 16 if (directory/'facades_lane_atlas.png').exists() and (directory/'facades_plaza_atlas.png').exists() else 12 if (directory/'facades_plaza_atlas.png').exists() else 8),'Invalid facade art: '+ident)
        require(not house.get('enter') or (house['art']==0 and house['h']>=5.0 and house['w']>=5.1),'Entrance not calibrated: '+ident)
        require(house.get('side_finish','limestone') in ('limestone','plaster'),'Unknown side finish: '+ident)
        kind=house.get('interior','basic')
        require(kind in ('basic','kitchen','store','workshop'),'Unknown interior preset: '+ident)
        require(kind=='basic' or (house.get('enter') and house['w']>=5.6 and house['d']>=4.8),'Interior preset needs a calibrated open house of at least 5.6 × 4.8 m: '+ident)
        require(kind=='basic' or (directory/'interior_atlas.png').exists(),'Missing interior_atlas.png: '+ident)
        require(not (config.get('organic_silhouettes',False) and house.get('enter') and house.get('damage')),'Damaged open house requires an explicit interior redesign: '+ident)
        require(type(house.get('upper_floor',False)) is bool,'upper_floor must be boolean: '+ident)
        require(type(house.get('balcony',False)) is bool,'balcony must be boolean: '+ident)
        if house.get('balcony'):require(not house.get('enter') and not house.get('damage') and house['h']>=5,'Decorative balcony requires intact closed facade: '+ident)
        if house.get('upper_floor'):require((directory/'loft_atlas.png').is_file(),'Missing loft_atlas.png: '+ident)
        if house.get('upper_floor'):require(house.get('enter') and kind=='store' and house['w']>=6.6 and house['d']>=6.0 and house['h']>=5.8 and not house.get('damage'),'Loft needs intact accessible store, minimum 6.6 × 6.0 × 5.8 m: '+ident)
        if house.get('enter'):
            a,b=(house['w'],house['d']) if house['rot']%180==0 else (house['d'],house['w'])
            x,y=house['x'],house['y']
            require(x-a/2>=xmin and x+a/2<=xmax and y-b/2>=ymin and y+b/2<=ymax,'Open room extends beyond map bounds: '+ident)
            for bx,by,bw,bd in config['boundary_boxes']:
                require(abs(bx-x)>=(bw+a)/2 or abs(by-y)>=(bd+b)/2,'Boundary intersects accessible room: '+ident)

    for i,box in enumerate(config['boundary_boxes']):
        vector(box,4,f'Boundary {i}');require(min(box[2:])>0,f'Invalid boundary {i}')
    for group in ('spawns','checkpoints'):
        require(config[group] or group=='checkpoints','At least one spawn required')
        names=set()
        for item in config[group]:
            ident=item['id'];require(ident not in names,'Duplicate '+group+' ID: '+ident);names.add(ident)
            vector(item['position'],3,ident);x,y,z=item['position']
            require(xmin<x<xmax and ymin<-z<ymax and in_floor(x,-z),'Outside floor: '+ident)
    require(type(config.get('organic_silhouettes',False)) is bool,'organic_silhouettes must be boolean')
    if config.get('organic_silhouettes',False):require((directory/'surfaces_ink_atlas.png').is_file(),'Missing surfaces_ink_atlas.png')
    for route in config.get('route_checks',[]):
        vector(route['start'],3,'Route start');vector(route['end'],3,'Route end')
        require(route['start'][1]==route['end'][1]==0,'Route checks ground only')
        for rect in route['forbid']:vector(rect,4,'Route forbidden rectangle');require(rect[0]<rect[2] and rect[1]<rect[3],'Invalid route rectangle')
    if 'painted_art' in config:
        art=config['painted_art'];vector(art['shadow_direction'],2,'Shadow direction')
        require(.1<=math.hypot(*art['shadow_direction'])<=1.5,'Shadow slope outside supported bounds')
        require(type(art['cobble_scale']) in (int,float) and 2<=art['cobble_scale']<=12,'Invalid cobble scale')
        require((directory/'cobbles_wide.png').is_file(),'Missing illustrated cobbles')
        require(set(art.get('rear_shutters',[]))<=ids,'Unknown rear shutter building')
    ink=resolve_linework(config)
    if ink:
        for k,lo,hi in [('crease_degrees',40,85),('min_edge_m',.08,1.0),('structure_radius_m',.003,.045),('detail_radius_m',.002,.03),('foliage_strength',0,1)]:
            require(type(ink.get(k)) in (int,float) and lo<=ink[k]<=hi,'Invalid linework '+k)
        require(type(ink.get('max_edges')) is int and 1<=ink['max_edges']<=6000,'Linework budget out of range')
        require(type(ink.get('foliage_rim_px')) is int and 1<=ink['foliage_rim_px']<=8,'Foliage rim out of range')
    require(config['cameras'],'No camera')
    names=set()
    for c in config['cameras']:
        require(re.fullmatch(r'[a-zA-Z0-9_-]+',c['id']) and c['id'] not in names,'Invalid/duplicate camera ID')
        names.add(c['id']);vector(c['pos'],3,'Camera position');vector(c['target'],3,'Camera target')
        require(c['pos']!=c['target'] and 10<=c['lens']<=100,'Bad camera')
    if 'overview' in config:
        c=config['overview']
        vector(c['pos'],3,'Overview position');vector(c['target'],3,'Overview target')
        require(c['pos']!=c['target'] and type(c['scale']) in (int,float) and math.isfinite(c['scale']) and c['scale']>0,'Invalid overview camera')
    dimensions={'barrels':(2,()), 'planters':(3,(2,)), 'trees':(3,(2,)), 'canopy_cards':(6,(3,4)), 'crates':(5,(2,3,4)), 'rubble_piles':(5,(2,3,4)), 'ivy_cards':(6,(3,4)), 'dapple_patches':(4,(2,3)), 'fountains':(3,(2,)), 'benches':(4,(3,)), 'market_stalls':(4,(3,)), 'arches':(4,(3,)), 'lane_details':(4,(3,)), 'ruins':(6,(2,3,4)), 'garden_beds':(4,(2,3))}
    for group,items in config.get('props',{}).items():
        require(group in dimensions,'Unknown prop group: '+group)
        n,pos=dimensions[group]
        for i,v in enumerate(items):
            if group=='planters' and len(v)==2: vector(v,2,'Planter');continue
            vector(v,n,f'{group}[{i}]')
            require(all(v[k]>0 for k in pos),f'Non-positive dimension: {group}[{i}]')
            if group=='garden_beds':require(in_floor(v[0],v[1]),'Garden bed outside floor')
            if group=='ruins':
                require(v[5]%90==0 and v[2]>=5 and v[3]>=4 and (directory/'facades_garden_atlas.png').is_file(), 'Invalid ruin dimensions, rotation or atlas')
                require(in_floor(v[0],v[1]),'Ruin outside floor')
            if group=='lane_details':require(v[0]<v[1] and in_floor(v[0],v[2]) and in_floor(v[1],v[2]),'Invalid lane details extent')
            if group in ('benches','market_stalls','arches'):require(v[2]%90==0,'Only axis-aligned prop rotations')
            if group in ('fountains','benches','market_stalls','arches'):require(in_floor(v[0],v[1]),'Prop outside floor: '+group)
    for f in ('facades_atlas.png','facades_extra_atlas.png','surfaces_atlas.png','foliage_atlas.png','canopy.png'):
        require((directory/f).is_file(),'Missing source texture: '+f)
    if not (directory/'surfaces_organic_atlas.png').exists():
        print('Warning: organic material atlas absent; legacy materials will be used.')
    print(f"Preflight passed: {len(config['houses'])} houses, {len(config['cameras'])} views, {sum(map(len,config.get('props',{}).values()))} configured props/groups.")

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('scene',type=Path,nargs='?',default=Path(__file__).with_name('scene.json'))
    args=p.parse_args()
    check(json.loads(args.scene.read_text()),args.scene.parent)
