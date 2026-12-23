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
xmin,ymin,xmax,ymax=cfg['bounds_xy'];xs=np.arange(xmin,xmax+.01,.1);zs=np.arange(-ymax,-ymin+.01,.1)
regions=cfg.get('floor_regions',[cfg['bounds_xy']])
assert j.get('floor_regions')==[[x0,-y1,x1,-y0] for x0,y0,x1,y1 in regions], 'Floor metadata mismatch'
surfaces=[{'rect':r,'height':0} for r in j['floor_regions']]+j.get('walk_surfaces',[])
heights=sorted(set(round(s['height'],5) for s in surfaces));shape=(len(xs),len(zs))
masks=np.zeros((len(heights),*shape),bool)
for s in surfaces:
 x0,z0,x1,z1=s['rect'];k=heights.index(round(s['height'],5))
 masks[k]|=np.outer((xs>=x0-1e-6)&(xs<=x1+1e-6),(zs>=z0-1e-6)&(zs<=z1+1e-6))
# Independent body clearance at each supported height. Only designated stair
# and platform boxes can be stepped onto; furniture remains solid.
free=masks.copy()
for k,y in enumerate(heights):
 for b in boxes:
  l,h=b['min'],b['max']
  if h[1]<=y+.10 or l[1]>=y+1.8:continue
  if b['id'].startswith('walk_surface_') and h[1]<=y+.205:continue
  free[k][np.ix_((xs>l[0]-.30+1e-6)&(xs<h[0]+.30-1e-6),(zs>l[2]-.30+1e-6)&(zs<h[2]+.30-1e-6))]=False
# Player footprint may span adjacent treads but not unsupported ledges.
for k,y in enumerate(heights):
 support=np.any(masks[np.abs(np.array(heights)-y)<=.205],axis=0)
 safe=support.copy()
 for dx,dz in [(3,0),(-3,0),(0,3),(0,-3)]:
  shifted=np.roll(support,(dx,dz),axis=(0,1))
  if dx>0:shifted[:dx,:]=False
  if dx<0:shifted[dx:,:]=False
  if dz>0:shifted[:,:dz]=False
  if dz<0:shifted[:,dz:]=False
  safe &= shifted
 free[k]&=safe
def grid(p):
 k=min(range(len(heights)),key=lambda k:abs(heights[k]-p[1]))
 assert abs(heights[k]-p[1])<=.04, ('Checkpoint/spawn height not supported',p)
 return(k,round((p[0]-xmin)/.1),round((p[2]+ymax)/.1))
start=grid(j['spawns'][0]['position']);assert free[start]
neighbors=[[i for i,z in enumerate(heights) if abs(y-z)<=.205] for y in heights]
seen={start};q=collections.deque([start]);parent={start:None}
while q:
 k,x,z=q.popleft()
 for xx,zz in [(x+1,z),(x-1,z),(x,z+1),(x,z-1)]:
  if 0<=xx<len(xs) and 0<=zz<len(zs):
   for nk in neighbors[k]:
    t=(nk,xx,zz)
    if free[t] and t not in seen:seen.add(t);q.append(t);parent[t]=(k,x,z)
for sp in j['spawns']:assert grid(sp['position']) in seen
points={c['id']:grid(c['position']) in seen for c in cfg['checkpoints']}
assert all(points.values()),points
rooms={}
for house in cfg['houses']:
 if not house.get('enter'):continue
 angle=math.radians(house['rot']);ca,sa=round(math.cos(angle)),round(math.sin(angle))
 def to_game(u,v):return [house['x']+u*ca-v*sa,0,-(house['y']+u*sa+v*ca)]
 rooms[house['id']]={'threshold':grid(to_game(.0065*house['w'],-house['d']/2+.43)) in seen,'center':grid(to_game(0,0)) in seen}
assert all(all(x.values()) for x in rooms.values()),rooms
leaks=sum(not masks[cell] for cell in seen);assert leaks==0
def inside(r,x,z):
 return r[0]-1e-5<=x<=r[2]+1e-5 and r[1]-1e-5<=z<=r[3]+1e-5
def supported(x,z,y):
 return any(abs(s['height']-y)<=.205 and inside(s['rect'],x,z) for s in surfaces)
def move(pos,dx,dz):
 x,y,z=pos;x+=dx;z+=dz
 for h in sorted({s['height'] for s in surfaces if abs(s['height']-y)<=.205 and inside(s['rect'],x,z)},reverse=True):
  if not all(supported(x+dx,z+dz,h) for dx,dz in [(0,0),(.30,0),(-.30,0),(0,.30),(0,-.30)]):continue
  if any(b['max'][1]>h+.10 and b['min'][1]<h+1.8 and not (b['id'].startswith('walk_surface_') and b['max'][1]<=h+.205) and x+.30>b['min'][0]+1e-5 and x-.30<b['max'][0]-1e-5 and z+.30>b['min'][2]+1e-5 and z-.30<b['max'][2]-1e-5 for b in boxes):continue
  return (x,h,z)
 return pos
def world(cell):
 k,x,z=cell;return(float(xs[x]),heights[k],float(zs[z]))
replays={}
for c in cfg['checkpoints']:
 if c['position'][1]<.5:continue
 node=grid(c['position']);path=[]
 while node is not None:path.append(node);node=parent[node]
 path.reverse();pos=world(path[0])
 # Replay grid path forward and reverse in <= 5 cm movement increments.
 for nodes in (path[1:],list(reversed(path[:-1]))):
  for cell in nodes:
   x,y,z=world(cell)
   for _ in range(2):pos=move(pos,(x-pos[0])/(2-_),(z-pos[2])/(2-_))
   assert abs(pos[0]-x)<1e-4 and abs(pos[2]-z)<1e-4, ('Controller replay blocked',c['id'],cell,pos)
  assert abs(pos[1]-world(nodes[-1])[1])<1e-4, ('Controller replay wrong endpoint height',c['id'],pos)
 replays[c['id']]={'up_and_back':True,'steps':len(path)-1}
# Independently prove alternate routes with forbidden central zones.
route_results={}
for t in cfg.get('route_checks',[]):
 route_mask=free[0].copy()
 for x0,z0,x1,z1 in t['forbid']:
  route_mask[np.ix_((xs>=x0)&(xs<=x1),(zs>=z0)&(zs<=z1))]=False
 _,sx,sz=grid(t['start']);_,ex,ez=grid(t['end'])
 assert route_mask[sx,sz] and route_mask[ex,ez],('Route endpoint blocked',t['id'])
 queue=collections.deque([(sx,sz,0)]);visited={(sx,sz)};dist=None
 while queue:
  x,z,n=queue.popleft()
  if (x,z)==(ex,ez):dist=n;break
  for xx,zz in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
   if 0<=xx<len(xs) and 0<=zz<len(zs) and route_mask[xx,zz] and (xx,zz) not in visited:
    visited.add((xx,zz));queue.append((xx,zz,n+1))
 assert dist is not None,('Alternate route not connected',t['id'])
 route_results[t['id']]={'connected':True,'grid_path_m':round(dist*.1,2)}
result={'visual':info,'collision':ci,'sky':si,'colliders':len(boxes),'alpha_cutouts':sum(x.get('alphaMode')=='MASK' for x in m['materials']),'connected_spawns':True,'checkpoints_connected':points,'rooms_connected':rooms,'route_checks':route_results,'controller_path_replays':replays,'walk_surfaces':len(j.get('walk_surfaces',[])),'reachable_height_levels':len({k for k,x,z in seen}),'ground_area_m2':round(sum(k==0 for k,x,z in seen)*.01,2),'upper_floor_area_m2':round(sum(heights[k]>=2.7-1e-5 for k,x,z in seen)*.01,2),'walkable_area_m2':round(len(seen)*.01,2),'outside_floor_cells_reached':leaks,'note':'Height-layered 10 cm occupancy graph, radius 0.30 m and step 0.205 m; not a compiled Rust gameplay test.'}
(root/'validation.json').write_text(json.dumps(result,indent=2));print(result)
