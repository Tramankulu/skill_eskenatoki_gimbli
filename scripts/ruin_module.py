"""Roofless masonry room; jagged walls, thick edges and matching ground colliders."""
import math,random

def place_ruins(props,face,box,tube,collider,sprite,road_poly,organic_rubble=False):
 for x,y,w,d,h,rot in props.get('ruins',[]):
  ca,sa=round(math.cos(math.radians(rot))),round(math.sin(math.radians(rot)))
  def q(a,b,c):return(x+a*ca-b*sa,y+a*sa+b*ca,c)
  def f(m,pts,uv=None):face(m,[q(*p) for p in pts],uv)
  def solid(label,a,b,z,ww,dd,hh,mat):
   X,Y,Z=q(a,b,z)
   if not organic_rubble:
    box(mat,X,Y,Z,ww if ca else dd,dd if ca else ww,hh,True,label);return
   local=random.Random(f'rubble:{x}:{y}:{a}:{b}')
   ring=[];top=[]
   for k in range(7):
    ang=math.tau*k/7+local.uniform(-.13,.13);rr=local.uniform(.77,.99)
    dx=math.cos(ang)*ww*.5*rr;dy=math.sin(ang)*dd*.5*rr
    ring.append((a+dx,b+dy,z));top.append((a+dx*.75,b+dy*.70,z+hh*local.uniform(.61,.97)))
   f('limestone',top)
   for k in range(7):f('limestone' if k<2 else mat,[ring[k],ring[(k+1)%7],top[(k+1)%7],top[k]])
   # identical conservative box to the legacy rubble mesh
   W,D=(ww,dd) if ca else (dd,ww)
   collider(label,(X-W/2,Y-D/2,Z),(X+W/2,Y+D/2,Z+hh))
  r=random.Random(f'{x}:{y}:{w}:{d}')
  # Each wall section is a solid low-to-high jagged mesh. Its AABB is conservative.
  def wall(a,b,aa,bb,height):
   dx=aa-a;dy=bb-b;ln=math.hypot(dx,dy);nx=-dy/ln*.22;ny=dx/ln*.22
   n=max(3,round(ln/.50));zs=[height*r.uniform(.65,1.03) for _ in range(n+1)]
   for i in range(n):
    t=i/n;t2=(i+1)/n;x0=a+dx*t;y0=b+dy*t;x1=a+dx*t2;y1=b+dy*t2
    for s,mat in [(-1,'ruin_art'),(1,'ruin_art_shade')]:
     f(mat,[(x0+s*nx,y0+s*ny,0),(x1+s*nx,y1+s*ny,0),(x1+s*nx,y1+s*ny,zs[i+1]),(x0+s*nx,y0+s*ny,zs[i])],[(t,0),(t2,0),(t2,zs[i+1]/h),(t,zs[i]/h)])
    f('limestone',[(x0-nx,y0-ny,zs[i]),(x1-nx,y1-ny,zs[i+1]),(x1+nx,y1+ny,zs[i+1]),(x0+nx,y0+ny,zs[i])])
   for t,z in [(0,zs[0]),(1,zs[-1])]:
    u=a+dx*t;v=b+dy*t;f('limestone_shade',[(u-nx,v-ny,0),(u+nx,v+ny,0),(u+nx,v+ny,z),(u-nx,v-ny,z)])
   pts=[q(u,v,z) for u in [min(a,aa)-abs(nx),max(a,aa)+abs(nx)] for v in [min(b,bb)-abs(ny),max(b,bb)+abs(ny)] for z in [0,max(zs)]]
   collider('ruin_wall',tuple(min(p[i] for p in pts) for i in range(3)),tuple(max(p[i] for p in pts) for i in range(3)))
  # Two real gaps: broad front entrance and a side breach opening to courtyard.
  wall(-w/2,-d/2,-1.05,-d/2,h*.85);wall(1.05,-d/2,w/2,-d/2,h*.77)
  wall(-w/2,-d/2,-w/2,d/2,h*.70)
  wall(w/2,-d/2,w/2,-.8,h*.74);wall(w/2,.85,w/2,d/2,h*.54)
  wall(-w/2,d/2,w/2,d/2,h*.73)
  road_poly('earth',[q(a,b,0)[:2] for a,b in [(-w/2+.24,-d/2+.24),(w/2-.24,-d/2+.24),(w/2-.24,d/2-.24),(-w/2+.24,d/2-.24)]],.018)
  # Exposed rafters lean against wall above head and rubble remains peripheral.
  for xx in [-w*.35,w*.35]:
   tube('timber_shade',q(xx,d/2-.25,h*.52),q(xx*.78,d/2-1.10,h*.85),.075,.055,5)
  for side in (-1,1):
   for j in range(5):
    u=side*(w/2-.70+r.uniform(-.12,.12));v=d/2-.67-j*.64
    solid('ruin_rubble',u,v,.025,.32+r.random()*.18,.29+r.random()*.2,.20+r.random()*.18,'limestone_shade')
   X,Y,Z=q(side*(w/2-.63),d/2-.70,.05);sprite('plant3',X,Y,Z,.82,1.05,math.radians(rot),True)


def place_garden_beds(props,road_poly,box,sprite):
 # Bordered planting islands with irregular painted soil, low kerbs and layered leaves.
 for x,y,w,d in props.get('garden_beds',[]):
  r=random.Random(f'bed:{x}:{y}')
  ring=[]
  for i in range(20):
   a=math.tau*i/20;rr=r.uniform(.9,1.06)
   ring.append((x+w*.5*math.cos(a)*rr,y+d*.5*math.sin(a)*rr))
  road_poly('earth_shade',ring,.025)
  for i in range(20):
   a=math.tau*i/20;xx=x+w*.5*math.cos(a);yy=y+d*.5*math.sin(a)
   box('stone_shade',xx,yy,.028,.20,.17,.085)
  for i in range(max(8,int(w*6))):
   xx=x+r.uniform(-.42,.42)*w;yy=y+r.uniform(-.30,.30)*d
   hh=r.uniform(.20,.65)
   sprite('plant%d'%r.choice([0,1,2,4,5,6]),xx,yy,.04,hh*.9,hh,r.uniform(0,math.tau),True)
