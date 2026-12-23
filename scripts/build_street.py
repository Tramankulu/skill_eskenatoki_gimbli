import bpy,math,random,json,sys
import numpy as np
from pathlib import Path
from mathutils import Vector
from collections import defaultdict
root=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else Path(__file__).resolve().parents[1]
A=root/'assets';P=root/'preview';T=A/'textures'
for d in [A,P,T]:d.mkdir(parents=True,exist_ok=True)
cfg=json.loads((root/'source/scene.json').read_text());slug=cfg['slug'];rng=random.Random(cfg['seed'])
sys.path.insert(0,str(root/'source'))
from interior_module import furnish
from plaza_module import place_plaza
from organic_module import roof, bent_trunk
from loft_module import loft
from arch_module import place_arches, lane_details
from ruin_module import place_ruins,place_garden_beds
from painted_details import painted_shadows,rear_shutters
from ink_module import apply_ink,foliage_rim,circle_path,explicit_ink,resolve_linework
linework=resolve_linework(cfg);ink_paths=[]
def add_ink_path(points,kind='detail',closed=False):
 if linework:ink_paths.append((points,kind,closed))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
B=defaultdict(lambda:[[],[],[]]);M={};C=[];WALK=[]
def load_pixels(p):
 im=bpy.data.images.load(str(p),check_existing=True);w,h=im.size[:];ar=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(ar);return ar.reshape(h,w,4)
facs=load_pixels(root/'source/facades_atlas.png');surfs=load_pixels(root/'source/surfaces_atlas.png');fol=load_pixels(root/'source/foliage_atlas.png')
def crop(ar,row,col,nr=2,nc=2):
 h,w,_=ar.shape
 return ar[round((nr-row-1)*h/nr)+2:round((nr-row)*h/nr)-2,round(col*w/nc)+2:round((col+1)*w/nc)-2].copy()
def mat(name,pix=None,color=(.45,.38,.28),alpha=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 nodes=m.node_tree.nodes;links=m.node_tree.links;nodes.clear();out=nodes.new('ShaderNodeOutputMaterial')
 e=nodes.new('ShaderNodeEmission');e.inputs['Color'].default_value=(*color,1);e.inputs['Strength'].default_value=1
 if pix is not None:
  im=bpy.data.images.new(name,width=pix.shape[1],height=pix.shape[0],alpha=alpha)
  im.pixels.foreach_set(np.ascontiguousarray(pix).ravel());im.filepath_raw=str(T/(name+'.png'));im.file_format='PNG';im.save();im.pack()
  tex=nodes.new('ShaderNodeTexImage');tex.image=im;links.new(tex.outputs['Color'],e.inputs['Color'])
  if alpha:
   trans=nodes.new('ShaderNodeBsdfTransparent');mix=nodes.new('ShaderNodeMixShader')
   links.new(tex.outputs['Alpha'],mix.inputs[0]);links.new(trans.outputs[0],mix.inputs[1]);links.new(e.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],out.inputs[0]);m.surface_render_method='DITHERED'
  else:links.new(e.outputs[0],out.inputs[0])
 else:links.new(e.outputs[0],out.inputs[0])
 M[name]=m
def tint(p,c):
 q=p.copy();q[:,:,:3]=np.clip(q[:,:,:3]*np.array(c)[None,None,:],0,1);return q
ink_path=root/'source/surfaces_ink_atlas.png'
ink=load_pixels(ink_path) if cfg.get('organic_silhouettes',False) and ink_path.exists() else None
facade_atlases=[facs]
if (root/'source/facades_extra_atlas.png').exists():facade_atlases.append(load_pixels(root/'source/facades_extra_atlas.png'))
if (root/'source/facades_plaza_atlas.png').exists():facade_atlases.append(load_pixels(root/'source/facades_plaza_atlas.png'))
if (root/'source/facades_lane_atlas.png').exists():facade_atlases.append(load_pixels(root/'source/facades_lane_atlas.png'))
if (root/'source/facades_garden_atlas.png').exists():facade_atlases.append(load_pixels(root/'source/facades_garden_atlas.png'))
for k,atlas in enumerate(facade_atlases):
 for i in range(4):
  p=crop(atlas,i//2,i%2);index=k*4+i
  mat('facade_%d_sun'%index,p);mat('facade_%d_shade'%index,tint(p,(.65,.73,.87)))
if (root/'source/facades_garden_atlas.png').exists():
 p=crop(facade_atlases[-1],1,1);mat('ruin_art',p);mat('ruin_art_shade',tint(p,(.64,.72,.84)))
for i,n in enumerate(['cobble','slate','stone','timber']):
 p=crop(ink,{'cobble':2,'slate':0,'stone':1,'timber':3}[n]//2,{'cobble':2,'slate':0,'stone':1,'timber':3}[n]%2) if ink is not None else crop(surfs,i//2,i%2);mat(n,p);mat(n+'_shade',tint(p,(.60,.69,.86)))
 if n=='timber':mat('timber_deep',tint(p,(.42,.49,.59)))
# Optional painted surface atlas (v0.5). Keep a fallback so older archives still work.
artmode=cfg.get('painted_art')
atlas_path=root/'source/surfaces_organic_atlas.png'
if atlas_path.exists():
 organic=load_pixels(atlas_path)
 for i,n in enumerate(['street_painted','plaster','limestone','earth']):
  pix=crop(ink,1,0) if ink is not None and n=='street_painted' else crop(ink,0,1) if ink is not None and n=='limestone' else crop(organic,i//2,i%2)
  if n=='street_painted' and artmode:continue
  mat(n,pix);mat(n+'_shade',tint(pix,(.57,.66,.85)))
  if n=='plaster':mat('interior_plaster',tint(pix,(.76,.70,.64)))
else:
 for n,base in [('street_painted','cobble'),('plaster','stone'),('limestone','stone'),('earth','cobble')]:
  M[n]=M[base];M[n+'_shade']=M[base+'_shade']
 M['interior_plaster']=M['stone_shade']
# v0.6 reusable interior surface/furniture paintings.
room_atlas=root/'source/interior_atlas.png'
if room_atlas.exists():
 room=load_pixels(room_atlas)
 for i,n in enumerate(['cupboard_art','hearth_art','rug_art','terracotta']):
  artpix=crop(room,i//2,i%2)
  mat(n,tint(artpix,(.73,.79,.91)))
  if n=='terracotta':mat('terracotta_light',artpix);mat('terracotta_deep',tint(artpix,(.53,.61,.75)))
else:
 for n,base in [('cupboard_art','timber_shade'),('hearth_art','stone_shade'),('rug_art','timber'),('terracotta','stone_shade'),('terracotta_light','stone'),('terracotta_deep','stone_shade')]:M[n]=M[base]
loft_atlas=root/'source/loft_atlas.png'
if loft_atlas.exists():
 art=load_pixels(loft_atlas)
 for i,n in enumerate(['loft_window','loft_quilt','loft_linen','loft_chest']):
  mat(n,crop(art,i//2,i%2))
else:
 for n,base in [('loft_window','interior_plaster'),('loft_quilt','rug_art'),('loft_linen','interior_plaster'),('loft_chest','cupboard_art')]:M[n]=M[base]
# painted plants as cropped alpha sprites; preserve green/yellow forms, remove pale halos
for i in [0,1,2,3,4,5,6,7]:
 p=crop(fol,i//4,i%4,2,4);r,g,b=p[:,:,0],p[:,:,1],p[:,:,2];s=np.maximum(np.maximum(r,g),b)-np.minimum(np.minimum(r,g),b)
 mask=(g>r*.85)&(g>b*1.03)&(s>.12)&(np.maximum(np.maximum(r,g),b)<.92)
 p[:,:,3]=np.clip((p[:,:,3]-.48)/.44,0,1)*mask
 yy,xx=np.where(p[:,:,3]>.45)
 if len(xx):p=p[max(0,yy.min()-2):yy.max()+3,max(0,xx.min()-2):xx.max()+3]
 if linework:p=foliage_rim(p,linework['foliage_rim_px'],linework['foliage_strength'])
 mat('plant%d'%i,p,alpha=True)
p=load_pixels(root/'source/canopy.png');p[:,:,3]=np.clip((p[:,:,3]-.54)/.40,0,1)
if linework:p=foliage_rim(p,linework['foliage_rim_px'],linework['foliage_strength'])
mat('canopy',p,alpha=True)
for n,c in {'ink':(.055,.059,.055),'darkwood':(.19,.12,.08),'metal':(.12,.15,.15),'glass':(.10,.19,.25),'rim':(.47,.35,.23),'stone_edge':(.69,.58,.40),'leaf_dark':(.09,.19,.095),'leaf_med':(.19,.32,.11),'leaf_light':(.34,.44,.12),'leaf_gold':(.52,.56,.14),'flower':(.91,.83,.57),'brick':(.52,.28,.18),'wallshadow':(.31,.38,.47),'ground':(.27,.34,.19)}.items():mat(n,color=c)
for n,c in {'water_deep':(.075,.24,.31),'water_ripple':(.35,.52,.53),'cloth_red':(.45,.17,.13),'cloth_cream':(.78,.68,.48),'fruit_gold':(.85,.53,.17),'fruit_red':(.56,.17,.12)}.items():mat(n,color=c)
if artmode:
 p=load_pixels(root/'source/cobbles_wide.png')
 mat('street_painted',p);mat('street_painted_shade',tint(p,(.40,.49,.69)));mat('street_painted_contact',tint(p,(.26,.33,.47)))
def face(m,pts,uv=None,scale=1.35):
 vs,fs,us=B[m];off=len(vs);vs.extend(pts);fs.append(tuple(range(off,off+len(pts))))
 if uv is None:
  n=(Vector(pts[1])-Vector(pts[0])).cross(Vector(pts[2])-Vector(pts[0]));k=max(range(3),key=lambda j:abs(n[j]));a,b=[j for j in range(3) if j!=k];uv=[(p[a]/scale,p[b]/scale) for p in pts]
 us.append(uv)
def box(m,x,y,z,w,d,h,coll=False,label='box'):
 pts=[(x+sx*w/2,y+sy*d/2,z+zz*h) for zz in [0,1] for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:face(m,[pts[i] for i in f])
 if coll:collider(label,(x-w/2,y-d/2,z),(x+w/2,y+d/2,z+h))
def collider(n,l,h):
 C.append({'id':n+'_%03d'%len(C),'min':[l[0],l[2],-h[1]],'max':[h[0],h[2],-l[1]]})
def tube(m,a,b,r1,r2,sides=8):
 a,b=Vector(a),Vector(b);v=(b-a).normalized();u=v.cross(Vector((0,0,1)))
 if u.length<.05:u=v.cross(Vector((1,0,0)))
 u.normalize();w=v.cross(u).normalized()
 p=[[tuple(c+r*(math.cos(k*math.tau/sides)*u+math.sin(k*math.tau/sides)*w)) for k in range(sides)] for c,r in [(a,r1),(b,r2)]]
 for k in range(sides):
  j=(k+1)%sides;face(m,[p[0][k],p[0][j],p[1][j],p[1][k]])
 face(m,p[0][::-1]);face(m,p[1])
def sprite(m,x,y,z,w,h,ang,cross=True):
 for a in ([ang,ang+math.pi/2] if cross else [ang]):
  dx=math.cos(a)*w/2;dy=math.sin(a)*w/2;face(m,[(x-dx,y-dy,z),(x+dx,y+dy,z),(x+dx,y+dy,z+h),(x-dx,y-dy,z+h)],[(0,0),(1,0),(1,1),(0,1)])
# Geometry and ink rims. Facade plane is whole painted drawing UV, not a tiled wall.
def house(id,x,y,w,d,h,rot,art,shade=False,damage=False,enter=False,side_finish='limestone',ivy=False,interior='basic',upper_floor=False,balcony=False):
 ca=round(math.cos(math.radians(rot)));sa=round(math.sin(math.radians(rot)))
 def q(a,b,c):return(x+a*ca-b*sa,y+a*sa+b*ca,c)
 def f(m,pts,uv=None,scale=1.3):face(m,[q(*p) for p in pts],uv,scale)
 def b(m,a,b,z,ww,dd,hh):
  X,Y,Z=q(a,b,z);box(m,X,Y,Z,ww if ca else dd,dd if ca else ww,hh)
 def local_collider(label,x0,x1,y0,y1,z0,z1):
  pts=[q(xx,yy,zz) for xx in [x0,x1] for yy in [y0,y1] for zz in [z0,z1]]
  collider(label,tuple(min(p[i] for p in pts) for i in range(3)),tuple(max(p[i] for p in pts) for i in range(3)))
 # rectangular house volume, visible front independent art, side/back actual depth
 front='facade_%d_%s'%(art,'shade' if shade else 'sun')
 st=side_finish+('_shade' if shade else '');other=side_finish+('' if shade else '_shade')
 # A complete facade on the exterior. When enter=True, art 0 has a known central doorway:
 # carve a true rectangular open passage (art above remains a painted arch).
 def patch(u0,u1,v0,v1):
  f(front,[((u0-.5)*w,-d/2,.05+(h-.05)*v0),((u1-.5)*w,-d/2,.05+(h-.05)*v0),((u1-.5)*w,-d/2,.05+(h-.05)*v1),((u0-.5)*w,-d/2,.05+(h-.05)*v1)],[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
 if enter:
  assert art==0, 'Open doorway calibrated for facade 0 only'
  a,bU,v=.415,.598,.465
  patch(0,a,0,1);patch(bU,1,0,1);patch(a,bU,v,1)
  # Stone jambs, ceiling, internal side walls, floor, and timber beams.
  x0=(a-.5)*w;x1=(bU-.5)*w;z1=.05+(h-.05)*v;door_x0,door_x1,door_z1=x0,x1,z1
  for xx in [x0,x1]:f('stone_shade',[(xx,-d/2,.05),(xx,-d/2+.24,.05),(xx,-d/2+.24,z1),(xx,-d/2,z1)])
  f('stone_shade',[(x0,-d/2,z1),(x1,-d/2,z1),(x1,-d/2+.24,z1),(x0,-d/2+.24,z1)])
  # Separate the interior plaster/stone from the sunlit exterior illustration.
  # The front slices form a real inner wall; do not show windows/flowers from inside.
  iy=-d/2+.24;zc=2.95
  for xa,xb,za,zb in [(-w/2,x0,.05,zc),(x1,w/2,.05,zc),(x0,x1,z1,zc)]:
   f('interior_plaster' if interior!='basic' else 'stone_shade',[(xa,iy,za),(xb,iy,za),(xb,iy,zb),(xa,iy,zb)],scale=2.4)
  for xx in [x0-.065,x1+.065]:
   b('darkwood',xx,iy+.025,.05,.10,.10,z1-.05)
  b('darkwood',(x0+x1)/2,iy+.025,z1,(x1-x0)+.23,.10,.12)

  f('terracotta' if interior=='kitchen' else 'timber_shade',[(-w/2+.1,-d/2,.024),(w/2-.1,-d/2,.024),(w/2-.1,d/2-.1,.024),(-w/2+.1,d/2-.1,.024)],scale=1.7)
  zc=2.95
  if not upper_floor:
   f('timber_shade',[(-w/2,-d/2,zc),(-w/2,d/2,zc),(w/2,d/2,zc),(w/2,-d/2,zc)])
   for yy in [-1.6,0,1.6]:b('timber_shade',0,yy,zc-.17,w-.05,.17,.19)
  for sx in [-1,1]:
   b('interior_plaster' if interior!='basic' else 'stone_shade',sx*(w/2-.14),0,.05,.22,d-.10,zc-.05)
   b('darkwood',sx*(w/2-.27),0,.06,.085,d-.30,.15)
  b('interior_plaster' if interior!='basic' else 'stone_shade',0,d/2-.14,.05,w-.24,.22,zc-.05)
  b('darkwood',0,d/2-.27,.06,w-.48,.08,.15)
  if interior!='basic':
   # Whole-wall art rather than repeating the same patch every metre.
   for sx in [-1,1]:
    xx=sx*(w/2-.266)
    f('interior_plaster',[(xx,-d/2+.24,.17),(xx,d/2-.26,.17),(xx,d/2-.26,zc),(xx,-d/2+.24,zc)],[(0,0),(1,0),(1,1),(0,1)])
   yy=d/2-.266
   f('interior_plaster',[(-w/2+.26,yy,.17),(w/2-.26,yy,.17),(w/2-.26,yy,zc),(-w/2+.26,yy,zc)],[(0,0),(1,0),(1,1),(0,1)])

  # Painted incoming sunlight on the floor, same coordinate frame as the doorway.
  if interior=='kitchen':
   f('terracotta_light',[(x0,-d/2+.25,.033),(x1,-d/2+.25,.033),(x1+.85,-.45,.033),(x0+.38,-.45,.033)],scale=1.7)
  furnish(interior,w,d,f,b,lambda label,*dims:local_collider(id+'_'+label,*dims),lambda m,a,bb,r1,r2,sides=12:tube(m,q(*a),q(*bb),r1,r2,sides),upper_floor=upper_floor)
  if upper_floor:
   def register_surface(x0,x1,y0,y1,z):
    pts=[q(xx,yy,z) for xx in (x0,x1) for yy in (y0,y1)]
    WALK.append({'rect':[min(p[0] for p in pts),min(-p[1] for p in pts),max(p[0] for p in pts),max(-p[1] for p in pts)],'height':z})
   loft(w,d,h,f,b,lambda label,*dims:local_collider(('walk_surface_' if label.startswith('walk_surface_') else '')+id+'_'+label,*dims),register_surface)
 elif damage and cfg.get('organic_silhouettes',False):
  # Missing top section: preserve the lower solid wall and paint the exposed
  # thickness. UVs retain the original artwork, no stretching into the hole.
  patch(0,1,0,.79)
  profile=[(0,1),(.12,1),(.19,.92),(.25,.95),(.33,.80),(.41,.84),(.48,.79),(.56,.90),(.63,.86),(.70,1),(1,1)]
  def fp(u,v,depth=0):return((u-.5)*w,-d/2+depth,.05+(h-.05)*v)
  for (u,v),(uu,vv) in zip(profile,profile[1:]):
   if v>.79 or vv>.79:
    uv=list(dict.fromkeys([(u,.79),(uu,.79),(uu,vv),(u,v)]));f(front,[fp(*p) for p in uv],uv)
   f('limestone_shade',[fp(u,v),fp(uu,vv),fp(uu,vv,.25),fp(u,v,.25)])
  # Dark room behind the upper opening; inaccessible building remains solid.
  f('plaster_shade',[fp(0,.78,.85),fp(1,.78,.85),fp(1,1,.85),fp(0,1,.85)])
  for u in [.20,.45,.68]:
   tube('timber_shade',q(*fp(u,.79,.29)),q(*fp(u,1.08,.40)),.045,.033,5)
 else:patch(0,1,0,1)
 f(other,[(-w/2,-d/2,.05),(-w/2,d/2,.05),(-w/2,d/2,h),(-w/2,-d/2,h)],scale=2.8)
 f(st,[(w/2,d/2,.05),(w/2,-d/2,.05),(w/2,-d/2,h),(w/2,d/2,h)],scale=2.8)
 f(side_finish+'_shade',[(w/2,d/2,.05),(-w/2,d/2,.05),(-w/2,d/2,h),(w/2,d/2,h)],scale=2.8)
 if artmode and id in artmode.get('rear_shutters',[]):rear_shutters(f,b,w,d,h,cfg['seed'],id)
 # ink boundary timber at eave with wavy small height
 for k in range(10):
  if damage and cfg.get('organic_silhouettes',False) and k in [2,3,4,5]:continue
  xa=-w/2-.06+k*(w+.12)/10;xb=xa+(w+.12)/10
  dz=.025*math.sin(k*1.6+art);ez=.025*math.sin((k+1)*1.6+art)
  f('darkwood',[(xa,-d/2-.09,h-.075+dz),(xb,-d/2-.09,h-.075+ez),(xb,-d/2-.09,h+.055+ez),(xa,-d/2-.09,h+.055+dz)])
  f('timber',[(xa,-d/2-.06,h+.07+dz),(xb,-d/2-.06,h+.07+ez),(xb,-d/2-.25,h+.035+ez),(xa,-d/2-.25,h+.035+dz)])

 # corner stone blocks and ink fine edges, naturally varying dimensions
 for side in [-1,1]:
  for iz in range(int(h/.48)):
   z=.15+iz*.48;wid=.13+rng.random()*.12
   b(st,side*w/2,-d/2-.025,z,wid,.12,.32+rng.random()*.10)
 if cfg.get('organic_silhouettes',False):
  # Fine contact lines anchor façade to the street, avoiding black global outlines.
  for k in range(9):
   xa=-w/2+k*w/9;xb=xa+w/9
   if enter and xa<door_x1 and xb>door_x0:continue
   f('timber_shade',[(xa,-d/2-.012,.048),(xb,-d/2-.012,.048),(xb,-d/2-.012,.085+.014*math.sin(k)),(xa,-d/2-.012,.084)])
 # upper window sills painted on facade, supported by thin physical plinth
 for u in [.25,.74]:
  b(st,(u-.5)*w,-d/2-.085,.632*h,.19*w,.14,.048)
  b('ink',(u-.5)*w,-d/2-.085,.626*h,.19*w,.12,.016)
 if balcony:
  # Raised closed-window balcony, decorative, no access from interior.
  z=h*.60;yy=-d/2-.38
  b('stone_shade',0,yy,z-.13,w*.55,.76,.13)
  b('darkwood',0,yy-.34,z+.78,w*.55,.055,.06)
  for k in range(13):
   xx=-w*.265+k*w*.53/12
   b('metal',xx,yy-.34,z,.027,.035,.78)
  for side in (-1,1):
   b('metal',side*w*.265,yy,z+.78,.04,.68,.06)
   for k in range(4):b('metal',side*w*.265,yy-.26+k*.17,z,.035,.035,.78)
 # sloped roof with ragged roof edge; ridge along x. One shed has missing front roof panel.
 ridge=h+1.9+rng.uniform(-.25,.25);e=.36
 if cfg.get('organic_silhouettes',False):
  roof(f,q,tube,w,d,h,ridge,damage,cfg['seed'],id)
 else:
  for side in [-1,1]:
   n=8
   for i in range(n):
    x0=-w/2-e+i*(w+2*e)/n;x1=-w/2-e+(i+1)*(w+2*e)/n
    aa=h+.13+rng.uniform(-.045,.045);bb=h+.13+rng.uniform(-.045,.045)
    if damage and side==-1 and i in [1,2,3]:
     # broken area, roof remains physically above street; exposed rafters
     f('slate_shade',[(x0,side*(d/2+e),aa),(x1,side*(d/2+e),bb),(x1,side*d*.24,h+(ridge-h)*.51),(x0,side*d*.29,h+(ridge-h)*.42)])
     p1=q(x0,side*(d/2+e),h+.15);p2=q(x0,0,ridge);tube('timber',p1,p2,.07,.07,4)
     continue
    roofmat='slate_shade' if side==1 else 'slate'
    f(roofmat,[(x0,side*(d/2+e),aa),(x1,side*(d/2+e),bb),(x1,0,ridge),(x0,0,ridge)],[(x0/1.45,0),(x1/1.45,0),(x1/1.45,d/2/1.35),(x0/1.45,d/2/1.35)])
   b('timber',0,side*(d/2+e),h+.02,w+2*e,.095,.10)
  b('slate_shade',0,0,ridge-.015,w+.65,.16,.17)
 for sx in [-1,1]:
  f(st if sx==1 else other,[(sx*w/2,-d/2,h),(sx*w/2,d/2,h),(sx*w/2,0,ridge-.03)])
 # chimney
 xx=w*.27;yy=d*.16;zz=h+1.36
 b('stone',xx,yy,zz,.52,.52,1.3);b('ink',xx,yy,zz+1.2,.65,.65,.07);b('stone_edge',xx,yy,zz+1.27,.64,.64,.13)
 b('brick',xx-.09,yy,zz+1.4,.15,.15,.34);b('brick',xx+.12,yy,zz+1.4,.15,.15,.28)
 # corner ivy and plants, low geometry details set back from walk
 for j in range(5):
  xp=(-.44 if j<3 else .44)*w+rng.uniform(-.12,.12);Y=-d/2-.22
  X,YY,Z=q(xp,Y,.055);hh=rng.uniform(.36,.78)
  sprite('plant%d'%rng.choice([0,1,2,4,5,6]),X,YY,Z,hh,.75*hh,math.radians(rot),True)
 if ivy or art in [0,3]:
  X,YY,Z=q(-w*.39,-d/2-.16,h*.43);sprite('plant3',X,YY,Z,1.4,1.7,math.radians(rot),False)
  if ivy:
   for j in range(3):
    X,YY,Z=q(-w*.43+.16*j,-d/2-.19-.018*j,h*.68-j*.49)
    sprite('plant3',X,YY,Z,1.0+.12*j,1.28+.18*j,math.radians(rot)+.045*j,False)
   X,YY,Z=q(w*.40,-d/2-.16,.08);sprite('plant4',X,YY,Z,1.02,1.03,math.radians(rot)+.17,True)

 # Building collides as an opaque block; no fictitious open entrances.
 if enter:
  local_collider(id+'_front_left',-w/2,door_x0,-d/2,-d/2+.25,0,h)
  local_collider(id+'_front_right',door_x1,w/2,-d/2,-d/2+.25,0,h)
  local_collider(id+'_lintel',door_x0,door_x1,-d/2,-d/2+.25,door_z1,h)
  local_collider(id+'_side_left',-w/2,-w/2+.25,-d/2,d/2,0,h)
  local_collider(id+'_side_right',w/2-.25,w/2,-d/2,d/2,0,h)
  local_collider(id+'_rear',-w/2,w/2,d/2-.25,d/2,0,h)
 else:local_collider(id,-w/2,w/2,-d/2,d/2,0,h)
# floor and curb. Uniform UV projections shared with painted shadow overlays.
def road_poly(m,p,z=.005):
 scale=artmode['cobble_scale'] if artmode and m.startswith('street_painted') else (1.65 if ink is not None else 2.5)
 face(m,[(x,y,z) for x,y in p],[(x/scale,y/scale) for x,y in p])
xmin,ymin,xmax,ymax=cfg['bounds_xy']
for x0,y0,x1,y1 in cfg.get('floor_regions',[cfg['bounds_xy']]):
 road_poly('street_painted',[(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
 collider('floor',(x0,y0,-.3),(x1,y1,0))
# Data-driven house placement, shared between visual geometry and collision boxes.
for item in cfg['houses']:house(**item)
# Perimeter walls, ends of T junction, start gate. Collidable.
for x,y,w,d in cfg['boundary_boxes']:
 box('stone_shade',x,y,.04,w,d,1.65,True,'boundary');box('stone_edge',x,y,1.69,w+.13,d+.13,.12)
# Low curbs add depth without hindering foot movement.
for side in [-1,1]:
 for j in range(42):
  y=-1.1+j*.59; x=side*(2.76+rng.uniform(-.035,.035));h=.09+rng.uniform(0,.035)
  box('stone_shade' if side>0 else 'stone',x,y,.02,.28,.58,h)
# Soft irregular dirt/grass borders between curb and facades, never screen-space effects.
for side in [-1,1]:
 for k in range(31):
  y0=-2+k*.86;y1=y0+.80;x0=side*(2.88+random.Random(k+41).uniform(-.07,.08))
  x1=side*(3.25+random.Random(k+91).uniform(.05,.35))
  road_poly('earth'+('_shade' if side>0 else ''),[(x0,y0),(x1,y0+.11),(x1,y1-.09),(x0,y1)],.009)
# Graphic painted shadow bands on ground; path remains traversable.
pts=[(3.0,-5), (3.0,26),(-.20,26)]
for i in range(36,-1,-1):
 y=-5+i*31/36;pts.append((.15+.45*math.sin(y*.75)+rng.uniform(-.15,.18),y))
if not artmode:road_poly('street_painted_shade',pts,.013)
# Leaf shadows layered along street and near walls.
for i in range(108):
 x=rng.uniform(-2.7,2.5);y=rng.choice([rng.uniform(-2,5.5),rng.uniform(13,17),rng.uniform(22,27)])
 if x>1:continue
 r=rng.uniform(.10,.47);n=rng.randint(6,10);p=[]
 for j in range(n):
  a=j*math.tau/n;rr=r*rng.uniform(.70,1.22);p.append((x+math.cos(a)*rr,y+math.sin(a)*rr*.74))
 if not artmode:road_poly('street_painted_shade',p,.015+i*.000008)
if artmode:painted_shadows(cfg,road_poly)
# barrels, rubble, planters and real colliders.
def barrel(x,y):
 tube('timber',(x,y,.04),(x,y,.84),.36,.34,12)
 for z in [.18,.67]:tube('ink',(x,y,z),(x,y,z+.065),.368,.368,12)
 collider('barrel',(x-.36,y-.36,.03),(x+.36,y+.36,.84))
 if linework:add_ink_path(circle_path(x,y,.84,.34,12),'detail',True)
def flowerpot(x,y,s=.7):
 tube('timber',(x,y,.045),(x,y,.53*s),.17*s,.29*s,10)
 tube('darkwood',(x,y,.52*s),(x,y,.56*s),.30*s,.30*s,10)
 sprite('plant1',x,y,.51*s,.95*s,.69*s,.4,True)
 collider('pot',(x-.29*s,y-.29*s,.04),(x+.29*s,y+.29*s,.56*s))
 if linework:add_ink_path(circle_path(x,y,.56*s,.30*s,10),'detail',True)
for x,y in cfg.get('props',{}).get('barrels',[(2.32,1.4),(-2.45,14.4),(2.65,21.1),(6.0,26.8)]):barrel(x,y)
for p in cfg.get('props',{}).get('planters',[(-2.55,.8),(-2.58,4.0),(-2.6,9.3),(-2.42,19.1),(2.66,11.0),(2.65,17.8),(-3.2,27.0)]):flowerpot(*p) if len(p)==3 else flowerpot(*p,rng.uniform(.8,1.10))
for i in range(34):
 x=rng.uniform(2.42,3.10);y=rng.uniform(-.3,5.7);r=rng.uniform(.10,.28);z=rng.uniform(.07,.17)
 # angular irregular rubble with darker underside
 p=[(x+r*math.cos(j*math.tau/5)*rng.uniform(.8,1.1),y+r*math.sin(j*math.tau/5),z) for j in range(5)]
 top=(x-.05,y+.04,z+r*.62)
 for j in range(5):face('stone' if j<3 else 'stone_shade',[p[j],p[(j+1)%5],top])
# inked organic plant masses. Branches with layered flat leaf silhouettes, deliberately NOT spherical trees.
def leaf_cluster(cx,cy,cz,s):
 for k in range(28):
  angle=rng.uniform(0,math.tau);r=s*math.sqrt(rng.random());x=cx+math.cos(angle)*r;y=cy+math.sin(angle)*r;z=cz+rng.uniform(-.42,.42)*s
  # oriented graphic leaf polygons with serrated contours
  a=rng.uniform(0,math.tau);u=Vector((math.cos(a),math.sin(a),rng.uniform(-.5,.5))).normalized();v=Vector((-u.y,u.x,rng.uniform(-.7,.7))).normalized()
  rad=rng.uniform(.15,.43)*s;cen=Vector((x,y,z));pts=[]
  for j in range(9):
   t=j*math.tau/9;rr=rad*rng.uniform(.65,1.13);pts.append(tuple(cen+rr*(math.cos(t)*u+math.sin(t)*v)))
  face(rng.choice(['leaf_dark','leaf_med','leaf_med','leaf_light','leaf_gold']),pts)
def tree(x,y,s):
 if cfg.get('organic_silhouettes',False):bent_trunk(tube,x,y,s,cfg['seed'])
 else:tube('timber',(x,y,.04),(x+.13*s,y,2.9*s),.31*s,.16*s,9)
 for j in range(7):
  a=j*math.tau/7;end=(x+math.cos(a)*1.5*s,y+math.sin(a)*1.4*s,3.45*s+rng.uniform(-.2,.62)*s)
  tube('darkwood',(x+.06,y,2.35*s),end,.10*s,.035*s,6)
  sprite('canopy',end[0],end[1],end[2]-.30*s,2.7*s,1.9*s,a,False)
  if cfg.get('organic_silhouettes',False):
   sprite('canopy',end[0]*.78+x*.22,end[1]*.78+y*.22,end[2]-.62*s,2.2*s,1.55*s,a+1.04,False)
 sprite('canopy',x,y,3.8*s,3.1*s,2.15*s,.7,False)
 collider('tree',(x-.28*s,y-.28*s,0),(x+.28*s,y+.28*s,2.8*s))
for p in cfg.get('props',{}).get('trees',[(-2.50,-.45,1.3),(4.0,25.5,1.15),(-6.9,24.8,1.05)]):tree(*p)
# Irregular branch illustration mounted on several non-coplanar physical planes.
# It is not a screen overlay: every layer has a world location and parallax.
for x,y,z,w,h,ang in cfg.get('props',{}).get('canopy_cards',[(-.90,1.1,3.8,4.1,2.1,0),(-1.35,2.15,4.2,3.5,2.0,.62),(-1.55,.2,3.5,3.2,1.6,-.52),(2.55,24.65,3.55,3.7,2.1,3.14),(4.1,25.3,4.0,4.1,2.2,2.4)]):
 sprite('canopy',x,y,z,w,h,ang,False)

# Reusable props: selected physical placements, not baked scenery.
for x,y,w,d,h in cfg.get('props',{}).get('crates',[]):
 box('timber',x,y,.04,w,d,h,True,'crate')
 for dz in [.10,h-.09]:
  box('darkwood',x,y,.04+dz,w+.035,d+.035,.065)
for x,y,w,d,h in cfg.get('props',{}).get('rubble_piles',[]):
 # Low irregular fractured masonry around a central collision volume.
 local=random.Random(round((x+30)*100+(y+40)*1000))
 for j in range(22):
  px=x+local.uniform(-.42,.42)*w;py=y+local.uniform(-.42,.42)*d;rr=local.uniform(.10,.26)
  zz=.04+local.uniform(.04,h*.58);a0=local.uniform(0,math.tau)
  ring=[];upper=[]
  for k in range(6):
   angle=a0+k*math.tau/6;rad=rr*local.uniform(.75,1.15)
   xx,yy=px+math.cos(angle)*rad,py+math.sin(angle)*rad*.75
   ring.append((xx,yy,.035+local.uniform(0,.035)))
   upper.append((px+(xx-px)*.73+.025,py+(yy-py)*.73,zz+local.uniform(-.025,.025)))
  face('limestone',upper,scale=1.1)
  for k in range(6):face('limestone' if k<2 else 'limestone_shade',[ring[k],ring[(k+1)%6],upper[(k+1)%6],upper[k]],scale=1.1)
 collider('rubble',(x-w*.5,y-d*.5,0),(x+w*.5,y+d*.5,h))
# Wall-mounted foliage cards (world coordinates, no collision).
for x,y,z,w,h,ang in cfg.get('props',{}).get('ivy_cards',[]):
 sprite('plant3',x,y,z,w,h,ang,False)
# Additional painted dapple from the low branch. Shared UVs avoid visible texture resets.
for cx,cy,sx,sy in cfg.get('props',{}).get('dapple_patches',[]):
 local=random.Random(round((cx+30)*100+(cy+40)*1000))
 for j in range(36):
  x=cx+local.uniform(-sx,sx);y=cy+local.uniform(-sy,sy)
  rr=local.uniform(.07,.22)
  pts=[(x+math.cos(k*math.tau/7)*rr*local.uniform(.65,1.15),y+math.sin(k*math.tau/7)*rr*.74) for k in range(7)]
  if not artmode:road_poly('street_painted_shade',pts,.020+j*.000005)
place_plaza(cfg.get('props',{}),face,box,tube,collider,add_ink_path if linework else None)
place_arches(cfg.get('props',{}),face,box,collider,add_ink_path if linework else None)
lane_details(cfg.get('props',{}),road_poly,box)
place_garden_beds(cfg.get("props",{}),road_poly,box,sprite)
place_ruins(cfg.get('props',{}),face,box,tube,collider,sprite,road_poly,organic_rubble=bool(artmode))
# Courtyard props and a low wall framing opening without blocking passage.
box('stone_shade',-11.10,7.05,.035,.40,2.0,.81,True,'courtyard_wall')
box('timber',-10.05,5.75,.35,.46,1.55,.12,True,'bench')
for yy in [5.18,6.30]:box('stone_shade',-10.05,yy,.045,.36,.21,.31)
flowerpot(-10.6,7.85,1.15);flowerpot(-9.8,5.67,1.05)
# Small flowers and layered foliage in the passage; keep checkpoint clear.
for i in range(18):
 x=rng.uniform(-10.9,-8.7);y=rng.choice([rng.uniform(5.55,5.85),rng.uniform(7.7,8.0)]);h=rng.uniform(.25,.68)
 sprite('plant%d'%rng.choice([0,1,2,4,5,6]),x,y,.04,h,h,rng.uniform(0,math.tau))
# Slim raised fabric awning, hand-painted colored stripes with irregular scalloped edge.
for i in range(10):
 y0=-.63+i*.55;y1=y0+.55
 shade='brick' if i%2==0 else 'stone_edge'
 face(shade,[(-3.01,y0,2.96),(-3.01,y1,2.96),(-2.39,y1,2.73),(-2.39,y0,2.73)])
 face(shade,[(-2.39,y0,2.73),(-2.39,y1,2.73),(-2.39,y1,2.63),(-2.39,(y0+y1)/2,2.57),(-2.39,y0,2.63)])
# Directional stone strips in street add visual breaks without collision.
for i in range(12):
 x=-2.72+i*.48
 box('stone_shade' if x>.2 else 'stone',x,24.05,.008,.45,.37,.025)
# Foliage beside facades and slightly protruding over the street.
for side in [-1,1]:
 for i in range(28):
  y=rng.uniform(-1,23.5);x=side*rng.uniform(2.7,2.87);h=rng.uniform(.20,.62)
  sprite('plant%d'%rng.choice([0,1,2,4,5,6]),x,y,.035,h*.8,h,rng.uniform(0,math.tau))
# distant bell tower built from original geometry, beyond playable boundary.
box('stone_shade',1.2,36.4,.1,3.0,3.0,10.1)
box('stone',1.2,34.87,8.0,2.9,.12,.23)
for x in [.55,1.85]:
 box('stone_edge',x,34.83,8.15,.66,.15,1.42)
 box('glass',x,34.74,8.28,.42,.07,1.00)
 face('glass',[(x-.21,34.70,9.28),(x+.21,34.70,9.28),(x,34.70,9.65)])
for x in [-.27,2.67]:box('stone',x,34.82,7.5,.20,.21,2.6)
box('stone_edge',1.2,36.4,9.78,3.12,3.12,.13)
box('stone_edge',1.2,36.4,10.0,3.18,3.18,.25)
base=[(-.45,34.75,10.25),(2.85,34.75,10.25),(2.85,38.05,10.25),(-.45,38.05,10.25)]
for i in range(4):face('slate_shade' if i in [1,2] else 'slate',[base[i],base[(i+1)%4],(1.2,36.4,14.5)])
tube('ink',(1.2,36.4,14.5),(1.2,36.4,15.15),.025,.018,6)
# World-space ink lines are added after all bound geometry, not to the physics mesh.
if linework:
 mat('ink_warm_line',color=(.037,.025,.018))
 mat('ink_cool_line',color=(.023,.029,.039))
 report=apply_ink(B,face,linework,cfg['seed'])
 report['manual_segments']=explicit_ink(face,ink_paths,linework,cfg['seed'])
 (A/'ink_report.json').write_text(json.dumps(report,indent=2))
 print('INK',report)
elif (A/'ink_report.json').exists():(A/'ink_report.json').unlink()
# create meshes
for m,(vs,fs,us) in B.items():
 if not fs:continue
 me=bpy.data.meshes.new(m);me.from_pydata(vs,[],fs);me.update();u=me.uv_layers.new(name='UVMap')
 for p,c in zip(me.polygons,us):
  for li,co in zip(p.loop_indices,c):u.data[li].uv=co
 o=bpy.data.objects.new(m,me);bpy.context.collection.objects.link(o);o.data.materials.append(M[m])
meshobjs=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in meshobjs:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(A/(slug+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_materials='EXPORT')
# collision mesh same game coords as JSON
vs=[];fs=[]
for c in C:
 l,h=c['min'],c['max'];x0,x1=l[0],h[0];y0,y1=-h[2],-l[2];z0,z1=l[1],h[1];i=len(vs)
 vs.extend([(x,y,z) for z in [z0,z1] for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]);fs.extend([tuple(i+j for j in p) for p in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
me=bpy.data.meshes.new('colliders');me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new('COLLISIONS',me);bpy.context.collection.objects.link(o)
for x in bpy.context.selected_objects:x.select_set(False)
o.select_set(True);bpy.ops.export_scene.gltf(filepath=str(A/(slug+'_collision.glb')),export_format='GLB',use_selection=True,export_yup=True,export_materials='NONE');o.hide_render=True;o.hide_set(True);o.select_set(False)
j={'name':cfg['name'],'axis':'glTF: +Y up, +X east, +Z south','units':'m','colliders':C,'spawns':cfg['spawns'],'checkpoints':cfg['checkpoints'],'floor_regions':[[x0,-y1,x1,-y0] for x0,y0,x1,y1 in cfg.get('floor_regions',[cfg['bounds_xy']])],'walk_surfaces':WALK,'camera_eye_height':1.68,'player_radius':.30,'walkable':'street, T junction, side courtyard, kitchen, store, east plaza, artisan lane, north garden and ruin'}
(A/(slug+'.json')).write_text(json.dumps(j,indent=2))
# No camera projection or postprocessed conceptual image: real render of actual unlit geometry.
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=8
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0
sc.world.use_nodes=True;wn=sc.world.node_tree.nodes;env=wn.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(T/'sky.png'),check_existing=True);env.image.pack();sc.world.node_tree.links.new(env.outputs[0],wn.get('Background').inputs[0]);wn.get('Background').inputs[1].default_value=1
def camera(n,pos,target,lens):
 bpy.ops.object.camera_add(location=pos);o=bpy.context.object;o.name=n;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;o.data.clip_end=350;return o
fps=[(camera(c['id'],c['pos'],c['target'],c['lens']),c['id']) for c in cfg['cameras']];c1=fps[0][0]
c3=camera('Overview',(32,-32,45),(0,13,0),45);c3.data.type='ORTHO';c3.data.ortho_scale=53
sc.camera=c1;sc.render.resolution_x=1440;sc.render.resolution_y=810;sc.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=str(root/'source'/(slug+'.blend')))
if '--source-renders' in sys.argv:
 for cam,n in fps+[(c3,'vista_general')]:
  sc.camera=cam;sc.render.filepath=str(P/(n+'.png'));bpy.ops.render.render(write_still=True)
print('COMPLETE',len(meshobjs),len(C))
