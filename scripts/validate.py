from pathlib import Path
import struct,json,collections,math,numpy as np
root=Path(__file__).resolve().parents[1];a=root/'assets';cfg=json.loads((root/'source/scene.json').read_text());slug=cfg['slug']
def inspect(p):
 b=p.read_bytes();magic,v,n=struct.unpack_from('<4sII',b);assert magic==b'glTF' and v==2 and n==len(b)
 l,t=struct.unpack_from('<I4s',b,12);assert t==b'JSON';j=json.loads(b[20:20+l])
 return j,{'meshes':len(j['meshes']),'triangles':sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']),'textures':len(j.get('textures',[]))}
m,info=inspect(a/(slug+'.glb'));c,ci=inspect(a/(slug+'_collision.glb'));sky,si=inspect(a/'rue_sky.glb')
assert all('KHR_materials_unlit' in x.get('extensions',{}) for x in m['materials'])
assert any(x.get('alphaMode')=='MASK' for x in m['materials'])
assert all('matrix' not in x and 'translation' not in x and 'rotation' not in x and 'scale' not in x for x in m['nodes'])
j=json.loads((a/(slug+'.json')).read_text());boxes=j['colliders'];assert ci['triangles']==12*len(boxes)
xmin,ymin,xmax,ymax=cfg['bounds_xy'];xs=np.arange(xmin,xmax+.01,.1);zs=np.arange(-ymax,-ymin+.01,.1);blocked=np.zeros((len(xs),len(zs)),bool)
for b in boxes:
 l,h=b['min'],b['max']
 if h[1]<=.10 or l[1]>=1.8:continue
 blocked[np.ix_((xs>l[0]-.30)&(xs<h[0]+.30),(zs>l[2]-.30)&(zs<h[2]+.30))]=True
def grid(p):return(round((p[0]-xmin)/.1),round((p[2]+ymax)/.1))
start=grid(j['spawns'][0]['position']);assert not blocked[start]
seen={start};q=collections.deque([start])
while q:
 x,z=q.popleft()
 for t in [(x+1,z),(x-1,z),(x,z+1),(x,z-1)]:
  if 0<=t[0]<len(xs) and 0<=t[1]<len(zs) and not blocked[t] and t not in seen:seen.add(t);q.append(t)
# The playable shape may be L-shaped rather than a single rectangle.
regions=cfg.get('floor_regions',[cfg['bounds_xy']])
assert j.get('floor_regions')==[[x0,-y1,x1,-y0] for x0,y0,x1,y1 in regions], 'Floor metadata mismatch'
floor=np.zeros_like(blocked)
for x0,y0,x1,y1 in regions:
 floor[np.ix_((xs>=x0-1e-6)&(xs<=x1+1e-6),(zs>=-y1-1e-6)&(zs<=-y0+1e-6))]=True
leaks=sum(not floor[q] for q in seen)
assert leaks==0,f'Accessible space outside floor regions: {leaks} grid cells'
for sp in j['spawns']:assert grid(sp['position']) in seen
points={c['id']:grid(c['position']) in seen for c in cfg['checkpoints']}
assert all(points.values()),points
# Independently verify all declared open houses at threshold and interior center.
rooms={}
for house in cfg['houses']:
 if not house.get('enter'):continue
 angle=math.radians(house['rot']);ca,sa=round(math.cos(angle)),round(math.sin(angle))
 def to_game(u,v):return [house['x']+u*ca-v*sa,0,-(house['y']+u*sa+v*ca)]
 threshold=to_game(.0065*house['w'],-house['d']/2+.43)
 center=to_game(0,0)
 rooms[house['id']]={'threshold':grid(threshold) in seen,'center':grid(center) in seen}
assert all(all(x.values()) for x in rooms.values()),rooms

result={'visual':info,'collision':ci,'sky':si,'colliders':len(boxes),'alpha_cutouts':sum(x.get('alphaMode')=='MASK' for x in m['materials']),'connected_spawns':True,'checkpoints_connected':points,'rooms_connected':rooms,'walkable_area_m2':round(len(seen)*.01,2),'outside_floor_cells_reached':leaks,'note':'2D occupancy test at 10 cm with radius 0.30 m; not a compiled Rust gameplay test.'}
(root/'validation.json').write_text(json.dumps(result,indent=2));print(result)
