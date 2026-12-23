#!/usr/bin/env python3
"""Add a secondary northern lane by opening two explicitly selected closed frontage sockets."""
import argparse,json,random
from pathlib import Path

def expand(config,left_id,right_id,seed=1944):
 c=json.loads(json.dumps(config));r=random.Random(seed)
 houses=c['houses'];chosen=[next((h for h in houses if h['id']==ident),None) for ident in (left_id,right_id)]
 if any(h is None or h.get('enter') or h.get('damage') or h['rot']%360!=0 for h in chosen):raise ValueError('Choose two intact, closed, south-facing frontage houses')
 a,b=chosen
 if b['x']-a['x']<20:raise ValueError('The two sockets must be at least 20 m apart')
 yedge=c['bounds_xy'][3];x0=12.;x1=c['bounds_xy'][2];depth=15.;new_y=yedge+depth
 # Require contiguous rectangular northern boundary segments across the existing east district.
 regions=sorted([f for f in c['floor_regions'] if abs(f[3]-yedge)<.05 and f[0]>=x0-.05],key=lambda f:f[0])
 if not regions or abs(regions[0][0]-x0)>.05 or abs(regions[-1][2]-x1)>.05 or any(abs(u[2]-v[0])>.05 for u,v in zip(regions,regions[1:])):raise ValueError('Unsupported north edge')
 walls=c['boundary_boxes'];remove=[w for w in walls if abs(w[1]+w[3]/2-yedge)<.3 and w[3]<1 and w[0]-w[2]/2>=x0-.3]
 if not remove:raise ValueError('Missing north boundary')
 for w in remove:walls.remove(w)
 c['bounds_xy'][3]=new_y;c['floor_regions'].append([x0,yedge,x1,new_y])
 walls.extend([[x0+.2,yedge+depth/2,.4,depth],[x1-.2,yedge+depth/2,.4,depth],[(x0+x1)/2,new_y-.2,x1-x0,.4]])
 # Move both closed houses to the new northern frontage: no deletion, two genuine openings.
 xa,xb=a['x'],b['x'];yfront=yedge+12.;slots=[x0+4.4+i*8 for i in range(6)]
 if slots[-1]+3.7>x1:raise ValueError('Northern extension needs minimum 48.1 m width')
 for h,x in zip(chosen,[slots[0],slots[4]]):h['x']=x;h['y']=yfront
 for i in (1,2,5):
  c['houses'].append(dict(id=f'garden_{i}',x=slots[i],y=yfront,w=7.1,d=5.1,h=round(r.uniform(4.75,5.75),2),rot=0,art={1:16,2:17,5:18}[i],shade=False,side_finish='plaster',ivy=True))
 props=c.setdefault('props',{});cy=yedge+6.6;rx=slots[3]
 props.setdefault('ruins',[]).append([rx,yfront,7.0,5.1,3.8,0])
 for x in [slots[0]+2,slots[2]-1.5,slots[4]+1.6]:
  props.setdefault('trees',[]).append([x,cy+2.35,.90])
  props.setdefault('dapple_patches',[]).append([x,cy,1.3,1.1])
 for x in [slots[1],slots[4]]:
  props.setdefault('benches',[]).append([x,cy+2.9,0,.9])
 for x in [slots[0]+.8,slots[2]+.8,slots[5]-1.5]:
  props.setdefault('planters',[]).append([x,cy+3.1,.85])
 # Irregular flower strips in front of blank rear walls; leave socket corridors open.
 for x in [xa+5,xb-5,xb+8]:
  props.setdefault('garden_beds',[]).append([x,yedge+2.1,4.0,1.30])
 for x in [slots[1]+1.6,slots[5]+.4]:
  props.setdefault('garden_beds',[]).append([x,yfront-3.3,2.7,.85])
 for x in [xa+5,xb-5]:
  props.setdefault('trees',[]).append([x,yedge+2.1,.84])
 for x in [xa,xb]:
  c['checkpoints'].append({'id':f'loop_socket_{int(x*100)}','position':[x,0,-(yedge+.5)]})
 c['checkpoints'] += [dict(id='garden_lane',position=[(xa+xb)/2,0,-cy]),dict(id='ruin_threshold',position=[rx,0,-(yfront-2.55+.6)]),dict(id='ruin_interior',position=[rx,0,-yfront])]
 start=[xa,0,-24.6];end=[xb,0,-24.6]
 # Constrain the two tests with mutually exclusive central strips.
 c['route_checks']=[dict(id='direct_plaza',start=start,end=end,forbid=[[x0,-new_y,x1,-yedge]]),
  dict(id='northern_bypass',start=start,end=end,forbid=[[xa+4,-yedge,xb-4,5]])]
 c['cameras'] += [dict(id='garden_lane',pos=[xa+1.6,cy-.7,1.72],target=[xb,cy+1.4,2.4],lens=20),
  dict(id='ruin_entry',pos=[rx-2.0,cy-1.6,1.72],target=[rx,yfront,2.15],lens=20),
  dict(id='ruin_inside',pos=[rx-.7,yfront-1.1,1.72],target=[rx+2.6,yfront+2.3,1.65],lens=20)]
 c['overview']={'pos':[82,-75,113],'target':[(c['bounds_xy'][0]+x1)/2,22,1.5],'scale':125}
 return c

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('destination',type=Path);p.add_argument('--left',required=True);p.add_argument('--right',required=True);p.add_argument('--seed',type=int,default=1944);a=p.parse_args()
 if a.destination.exists():p.error('Destination already exists')
 a.destination.write_text(json.dumps(expand(json.loads(a.source.read_text()),a.left,a.right,a.seed),indent=2))
