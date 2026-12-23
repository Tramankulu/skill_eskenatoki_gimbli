"""Segmented masonry gateway with actual open arch and matching conservative pillars."""
import math

def place_arches(props,face,box,collider,ink_path=None):
 for x,y,rot,width in props.get('arches',[]):
  ca,sa=round(math.cos(math.radians(rot))),round(math.sin(math.radians(rot)))
  def q(a,b,c):return(x+a*ca-b*sa,y+a*sa+b*ca,c)
  def solid(label,a,b,z,w,d,h,mat):
   xx,yy,zz=q(a,b,z);box(mat,xx,yy,zz,w if ca else d,d if ca else w,h,True,label)
  r=width/2;th=.57;spring=2.58;depth=.84
  for side in (-1,1):
   solid('arch_pier',side*(r+th/2),0,0,th,depth,spring,'limestone' if side==1 else 'limestone_shade')
   solid('arch_plinth',side*(r+th/2),0,.025,th+.22,depth+.20,.22,'stone_shade')
   # raised moulding, no fictitious floor blocker
   xx,yy,zz=q(side*(r+th/2),0,spring-.12);box('stone_edge',xx,yy,zz,(th+.13) if ca else depth+.12,(depth+.12) if ca else th+.13,.12)
  n=17
  def pt(rad,t,b):return q(rad*math.cos(t),b,spring+rad*math.sin(t))
  for i in range(n):
   a=i*math.pi/n;b=(i+1)*math.pi/n
   for v in [-depth/2,depth/2]:
    face('limestone' if v<0 else 'limestone_shade',[pt(r,a,v),pt(r+th,a,v),pt(r+th,b,v),pt(r,b,v)],scale=1.5)
    # Thin dark seam in each stone, not a gap through the geometry.
    t=a+.009
    face('darkwood',[pt(r,a,v*1.008),pt(r+th,a,v*1.008),pt(r+th,t,v*1.008),pt(r,t,v*1.008)])
   for rad,m in [(r,'limestone_shade'),(r+th,'stone_edge')]:
    face(m,[pt(rad,a,-depth/2),pt(rad,b,-depth/2),pt(rad,b,depth/2),pt(rad,a,depth/2)],scale=1.3)
  if ink_path:
   for v in [-depth/2,depth/2]:
    for rad in (r,r+th):ink_path([pt(rad,i*math.pi/n,v) for i in range(n+1)],'structure')
  # Upper arch conservatively represented above standing head, not across the path.
  corners=[q(a,b,z) for a in [-r-th,r+th] for b in [-depth/2,depth/2] for z in [spring,spring+r+th]]
  collider('arch_upper',tuple(min(p[i] for p in corners) for i in range(3)),tuple(max(p[i] for p in corners) for i in range(3)))

def lane_details(props,road_poly,box):
 import random
 for x0,x1,y,half in props.get('lane_details',[]):
  r=random.Random(f"{x0}:{x1}:{y}")
  # Shared road UVs; colour variant follows intentionally irregular shadow edge.
  edge=[(x0+(x1-x0)*i/24,y+.90+.18*math.sin(i*.65)+r.uniform(-.10,.10)) for i in range(25)]
  road_poly('street_painted_shade',[(x0,y-half),(x1,y-half)]+list(reversed(edge)),.013)
  for side in (-1,1):
   for j in range(int((x1-x0)/.68)):
    x=x0+.34+j*.68
    box('stone' if side>0 else 'stone_shade',x,y+side*(half+r.uniform(-.035,.035)),.012,.65,.24,.065+r.uniform(0,.025))
