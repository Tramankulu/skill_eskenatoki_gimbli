"""Geometry-based illustrative linework. World-space, unlit, camera-independent.
Extract only hard feature edges of original polygons; never triangle diagonals.
"""
import math,random,collections

# Strong illustrated contour is the default for new and unspecified scenes.
BOLD_LINEWORK = {
    'crease_degrees':58,'min_edge_m':.24,
    'structure_radius_m':.045,'detail_radius_m':.030,
    'foliage_rim_px':6,'foliage_strength':.84,'max_edges':1600,
}

def resolve_linework(config):
    """Default to bold. Partial dict overrides allowed; explicit false disables."""
    value=config.get('linework',{})
    if value is False:return None
    if not isinstance(value,dict):raise ValueError('linework must be an object or false')
    extra=set(value)-set(BOLD_LINEWORK)
    if extra:raise ValueError('Unknown linework field: '+', '.join(sorted(extra)))
    return {**BOLD_LINEWORK,**value}

def minus(a,b):return tuple(x-y for x,y in zip(a,b))
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def times(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
    n=math.sqrt(dot(a,a))
    return times(a,1/n) if n>1e-10 else None
def normal(p):
    for i in range(1,len(p)-1):
        n=unit(cross(minus(p[i],p[0]),minus(p[i+1],p[0])))
        if n:return n

def material_kind(m):
    if m.startswith(('street_','plant','leaf','earth','ink','terracotta','loft_','canopy','interior_plaster')) or m in ('ground','water_ripple','glass','wallshadow'):return None
    if m.startswith(('facade_','ruin_art','slate','plaster')):return 'structure'
    if m.startswith(('stone','limestone','timber','darkwood','metal','cupboard','hearth','rim','brick','cloth','fruit','water_deep')):return 'detail'
    return None

def feature_edges(buckets,angle=58,min_length=.24,max_edges=1600):
    """Deduplicate coincident polygon edges across material buckets. Select crease/open edges.
    Use original n-gons, not exported triangles. Budget regular detail separately from structure.
    """
    lookup=collections.defaultdict(list);points={}
    for m,(vs,fs,_) in buckets.items():
        kind=material_kind(m)
        if not kind:continue
        for f in fs:
            pts=[tuple(vs[i]) for i in f];n=normal(pts)
            if not n:continue
            for a,b in zip(pts,pts[1:]+pts[:1]):
                if math.dist(a,b)<min_length or max(a[2],b[2])<.075:continue
                ka,kb=(tuple(round(c*10000) for c in p) for p in (a,b))
                if ka==kb:continue
                k=tuple(sorted((ka,kb)));points.setdefault(ka,a);points.setdefault(kb,b)
                lookup[k].append((m,n,kind))
    cosine=math.cos(math.radians(angle));choices={'structure':[],'detail':[]}
    for key,adj in lookup.items():
        a,b=(points[k] for k in key);L=math.dist(a,b);mats=[e[0] for e in adj]
        # Smooth cylinder side seams and coplanar divisions are not inked.
        crease=any(abs(dot(n,nn))<cosine for j,(_,n,_) in enumerate(adj) for _,nn,_ in adj[j+1:])
        # Opening roof edges only; do not outline every facade patch/texture seam.
        open_crease=len(adj)==1 and mats[0].startswith(('slate','ruin_art','cloth'))
        if not (crease or open_crease):continue
        kind='structure' if any(e[2]=='structure' for e in adj) else 'detail'
        # Avoid high-frequency scratches along low curb segments at ground level.
        if kind=='detail' and L<.42 and max(a[2],b[2])<.18:continue
        # Prefer larger functional edges but reserve space for small props.
        score=L*(1.15 if crease else .85)
        choices[kind].append((score,key,a,b))
    # Deterministic limits, structural quota then details, reuse unused allocation.
    sc=sorted(choices['structure'],reverse=True);de=sorted(choices['detail'],reverse=True)
    sl=min(len(sc),round(max_edges*.58));dl=min(len(de),max_edges-sl)
    sl=min(len(sc),max_edges-dl)
    return [('structure',a,b) for _,_,a,b in sc[:sl]]+[('detail',a,b) for _,_,a,b in de[:dl]],{k:len(v) for k,v in choices.items()}

def draw_stroke(face,a,b,radius,r,material):
    """Crossed tapered ink ribbons. Centered on edge; variable radius, no physics."""
    d=unit(minus(b,a))
    if d is None:return
    u=unit(cross(d,(0,0,1))) or unit(cross(d,(1,0,0)));v=cross(d,u)
    # rotate square so a visible stroke is not axis-dependent.
    u,v=unit(plus(u,v)),unit(minus(v,u))
    t=(0,.46,1) if math.dist(a,b)>.95 else (0,1)
    rings=[]
    for i,tt in enumerate(t):
        pos=plus(a,times(minus(b,a),tt))
        rr=radius*r.uniform(.76,1.22)
        if i and i<len(t)-1:pos=plus(pos,times(u,r.uniform(-.18,.18)*radius))
        rings.append([plus(pos,times(w,rr)) for w in (u,v,times(u,-1),times(v,-1))])
    # Two double-sided crossed ribbons instead of a closed tube: substantially
    # fewer triangles; one ribbon is visible at almost any camera angle.
    for low,high in zip(rings,rings[1:]):
        for j in (0,1):face(material,[low[j],low[j+2],high[j+2],high[j]])

def circle_path(x,y,z,r,n):
    # Match the orientation of the vertical tube primitive exactly.
    return [(x-r*math.sin(k*math.tau/n),y+r*math.cos(k*math.tau/n),z) for k in range(n)]

def explicit_ink(face,paths,cfg,seed):
    count=0
    for pts,kind,closed in paths:
        radius=cfg['structure_radius_m'] if kind=='structure' else cfg['detail_radius_m']
        for a,b in zip(pts,pts[1:]+([pts[0]] if closed else [])):
            draw_stroke(face,a,b,radius,random.Random(f'{seed}:manual:{a}:{b}'),'ink_warm_line')
            count+=1
    return count

def apply_ink(buckets,face,cfg,seed):
    edges,candidates=feature_edges(buckets,cfg['crease_degrees'],cfg['min_edge_m'],cfg['max_edges'])
    counts=collections.Counter()
    for kind,a,b in edges:
        r=random.Random(f'{seed}:ink:{a}:{b}')
        radius=cfg['structure_radius_m'] if kind=='structure' else cfg['detail_radius_m']
        # A variation in tone and width resembles ink wash, not a pure black stroke.
        material='ink_warm_line' if kind=='detail' or r.random()<.30 else 'ink_cool_line'
        draw_stroke(face,a,b,radius,r,material);counts[kind]+=1
    return {'candidates':candidates,'selected':dict(counts),'total_edges':len(edges)}

def foliage_rim(p,radius=2,strength=.65):
    """Bake a dark inner edge into existing alpha-cutout material without changing alpha."""
    import numpy as np
    mask=p[:,:,3]>=.46
    inner=mask.copy()
    # Padding is transparent, so crop-edge foliage follows the same rule.
    padded=np.pad(mask,radius,constant_values=False)
    h,w=mask.shape
    for dx,dy in ((radius,0),(-radius,0),(0,radius),(0,-radius),(radius,radius),(-radius,-radius),(radius,-radius),(-radius,radius)):
        inner &= padded[radius+dy:radius+dy+h,radius+dx:radius+dx+w]
    rim=mask & ~inner
    q=p.copy()
    q[rim,:3]=q[rim,:3]*(1-strength)+np.array([.055,.078,.028])*strength
    return q
