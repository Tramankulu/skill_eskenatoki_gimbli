#!/usr/bin/env python3
"""Append an original east-facing lane from reusable paired frontage modules.
Works on a rectangular east edge with a matching full-height boundary wall.
Input remains unchanged; emits a flattened, editable scene JSON.
"""
import argparse,json,random
from pathlib import Path

def expand(config,count=3,seed=1944,relocate=None):
    if not 1<=count<=6:raise ValueError('count must be 1..6')
    c=json.loads(json.dumps(config));r=random.Random(seed)
    old=max(c['floor_regions'],key=lambda x:x[2]);x0,y0,edge,y1=old
    if y1-y0<17:raise ValueError('At least 17 m of edge depth required')
    walls=c['boundary_boxes']
    candidates=[b for b in walls if abs(b[0]+b[2]/2-edge)<.26 and b[3]>=y1-y0-.3 and b[2]<1]
    if len(candidates)!=1:raise ValueError('Expected exactly one full east boundary wall')
    walls.remove(candidates[0]);new_edge=edge+7.5*count+(5.0 if relocate else 0.0)
    center=(y0+y1)/2
    # Moving an existing end-cap is explicit, never silently delete a building.
    for h in c['houses']:
        angle=h['rot']%180;dx=(h['w'] if angle==0 else h['d'])/2;dy=(h['d'] if angle==0 else h['w'])/2
        if h['x']+dx>=edge-.65 and h['y']-dy<center+2.4 and h['y']+dy>center-2.4:
            if h['id']!=relocate:raise ValueError('Blocked socket: '+h['id']+'; pass --relocate only if intended')
            h['x']=new_edge-dx-.55
    c['bounds_xy'][2]=new_edge
    c['floor_regions'].append([edge,y0,new_edge,y1])
    walls.extend([[edge+(new_edge-edge)/2,y0+.2,new_edge-edge,.4],[edge+(new_edge-edge)/2,y1-.2,new_edge-edge,.4],[new_edge-.2,center,.4,y1-y0]])
    prefix=f'lane_{int(edge*10)}'
    props=c.setdefault('props',{})
    props.setdefault('arches',[]).append([edge+.45,center,90,5.3])
    props.setdefault('lane_details',[]).append([edge,new_edge,center,3.0])
    for i in range(count):
        x=edge+3.75+i*7.5
        for side in (-1,1):
            ident=f'{prefix}_{i}_{"north" if side==1 else "south"}'
            c['houses'].append(dict(id=ident,x=x,y=center+side*6.05,w=7.1,d=5.5,h=round(r.uniform(5.15,6.1),2),rot=0 if side==1 else 180,art=12+(i*2+(side==1))%4,shade=side==-1,side_finish='plaster' if i%2 else 'limestone',ivy=i%2==0,balcony=(side==1 and i%2==1)))
            if i==count-1 and side==1 and count>=3:
                # The calibrated open doorway uses facade 0; never fake a new opening by stretching art.
                h=c['houses'][-1];h.update(art=0,enter=True,interior='workshop',balcony=False)
                c['checkpoints'].append({'id':ident+'_workshop','position':[x,0,-h['y']]})
                c['cameras'].append({'id':ident+'_workshop','pos':[x,h['y']-1.6,1.72],'target':[x,h['y']+1.6,1.5],'lens':20})
            props.setdefault('planters',[]).append([x+(-1.9 if side==1 else 1.9),center+side*2.9,round(r.uniform(.85,1.15),2)])
            props.setdefault('dapple_patches',[]).append([x,center+side*1.7,1.3,.55])
        props.setdefault('trees',[]).append([x+2.25,center+(-1 if i%2 else 1)*2.65,.85])
        props.setdefault('benches',[]).append([x-.6,center+(-1 if i%2 or (i==count-1 and count>=3) else 1)*2.75,0 if i%2==0 else 180,.85])
        c['checkpoints'].append({'id':f'{prefix}_checkpoint_{i}','position':[x,0,-center]})
    c['checkpoints'].append({'id':f'{prefix}_socket','position':[edge+.4,0,-center]})
    c['cameras'] += [{'id':f'{prefix}_entrance','pos':[edge-6.0,center,1.72],'target':[edge+8,center,3.2],'lens':20},
                     {'id':f'{prefix}_street','pos':[edge+7,center+.7,1.72],'target':[new_edge-3.5,center,2.7],'lens':20}]
    mid=(c['bounds_xy'][0]+new_edge)/2
    c['overview']={'pos':[mid+53,-72,100],'target':[mid,15,2],'scale':max(114,new_edge-c['bounds_xy'][0]+38)}
    return c

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('destination',type=Path);p.add_argument('--count',type=int,default=3);p.add_argument('--seed',type=int,default=1944);p.add_argument('--relocate');a=p.parse_args()
    if a.destination.exists():p.error('Destination already exists')
    c=expand(json.loads(a.source.read_text()),a.count,a.seed,a.relocate);a.destination.write_text(json.dumps(c,indent=2))
