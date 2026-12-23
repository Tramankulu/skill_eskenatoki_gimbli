"""Static illustrated shadows clipped to floor rectangles; original decorative rear-wall shutters."""
import math,random

def hull(points):
    p=sorted(set(points))
    def half(seq):
        out=[]
        for a in seq:
            while len(out)>1 and ((out[-1][0]-out[-2][0])*(a[1]-out[-1][1])-(out[-1][1]-out[-2][1])*(a[0]-out[-1][0]))<=1e-8:out.pop()
            out.append(a)
        return out
    return half(p)[:-1]+half(p[::-1])[:-1]

def clip(poly,rect):
    for axis,edge,sign in [(0,rect[0],1),(0,rect[2],-1),(1,rect[1],1),(1,rect[3],-1)]:
        out=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            da=(a[axis]-edge)*sign;db=(b[axis]-edge)*sign
            if da>=0:out.append(a)
            if (da>=0)!=(db>=0):
                t=da/(da-db);out.append(tuple(a[i]+(b[i]-a[i])*t for i in (0,1)))
        poly=out
    # Clean clipped duplicates and discard zero-area pieces.
    clean=[]
    for p in poly:
        if not clean or math.dist(p,clean[-1])>1e-6:clean.append(p)
    if len(clean)>2 and math.dist(clean[0],clean[-1])<1e-6:clean.pop()
    area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(clean,clean[1:]+clean[:1])))*.5
    return clean if len(clean)>=3 and area>1e-6 else []

def ink_edge(poly,seed,key):
    # Small irregularities on shadow edges, without changing the broad silhouette.
    r=random.Random(f'{seed}:edge:{key}')
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
        n=max(1,round(L/.36))
        for j in range(n):
            t=j/n;off=0 if j==0 else r.uniform(-.10,.10)*min(1,L)
            out.append((a[0]+dx*t-dy/L*off,a[1]+dy*t+dx/L*off))
    return out

def painted_shadows(cfg,road_poly):
    direction=cfg['painted_art']['shadow_direction']
    floors=cfg.get('floor_regions',[cfg['bounds_xy']])
    def paint(mat,pts,z):
        for rect in floors:
            p=clip(pts,rect)
            if p:road_poly(mat,p,z)
    for i,house in enumerate(cfg['houses']):
        x,y,w,d,h,rot=(house[a] for a in ('x','y','w','d','h','rot'))
        ca,sa=round(math.cos(math.radians(rot))),round(math.sin(math.radians(rot)))
        def p(a,b,z):return(x+a*ca-b*sa+direction[0]*z,y+a*sa+b*ca+direction[1]*z)
        corners=[p(a,b,0) for a in (-w/2,w/2) for b in (-d/2,d/2)]
        eaves=[p(a,b,h) for a in (-w/2-.35,w/2+.35) for b in (-d/2-.35,d/2+.35)]
        ridge=[p(a,0,h+1.9) for a in (-w/2-.35,w/2+.35)]
        paint('street_painted_shade',ink_edge(hull(corners+eaves+ridge),cfg['seed'],house['id']),.0095+i*.000003)
        # narrow deeper contact band, derived from actual base not independent decals
        paint('street_painted_contact',hull(corners+[p(a,b,.72) for a in (-w/2,w/2) for b in (-d/2,d/2)]),.012+i*.000003)
    # Canopy cards also cast graphic leaf clusters from their actual locations.
    sources=list(cfg.get('props',{}).get('trees',[]))
    sources.extend((x+direction[0]*(z-3.2*w/3.5),y+direction[1]*(z-3.2*w/3.5),w/3.5) for x,y,z,w,h,ang in cfg.get('props',{}).get('canopy_cards',[]))
    for i,(x,y,s) in enumerate(sources):
        r=random.Random(f"{cfg['seed']}:shadow:{i}")
        cx=x+direction[0]*3.2*s;cy=y+direction[1]*3.2*s
        # clumps of overlapping irregular leaves, no uniform circle or screen overlay
        for j in range(26):
            ang=r.uniform(0,math.tau);dist=r.uniform(.15,1.8)*s
            xx=cx+math.cos(ang)*dist;yy=cy+math.sin(ang)*dist*.78
            rx=r.uniform(.22,.62)*s;ry=rx*r.uniform(.65,.94)
            pts=[]
            for k in range(10):
                a=k*math.tau/10;v=r.uniform(.72,1.25)
                pts.append((xx+math.cos(a)*rx*v,yy+math.sin(a)*ry*v))
            paint('street_painted_shade',pts,.011+i*.000003+j*.0000001)

def rear_shutters(f,b,w,d,h,seed,key):
    # Closed decorative shutters; no cutouts or physical change to collision.
    rng=random.Random(f'{seed}:rear:{key}')
    for u in (-.26,.26):
        xx=u*w;z=h*.56;ww=min(1.02,w*.19);hh=min(1.32,h*.27)
        yy=d/2+.024
        b('darkwood',xx,yy,z,ww+.12,.06,hh+.14)
        b('glass',xx,yy+.036,z+.06,ww,.026,hh)
        b('timber_shade',xx,yy+.06,z+.06,.055,.05,hh)
        b('timber_shade',xx,yy+.06,z+hh*.53,ww,.05,.055)
        for side in (-1,1):
            sx=xx+side*(ww*.51+ww*.25);sw=ww*.48
            b('timber_shade',sx,yy+.035,z+.06,sw,.06,hh)
            for k in range(7):
                b('timber',sx,yy+.077,z+.105+k*(hh-.10)/7,sw*.94,.025,.048)
            b('metal',sx,yy+.099,z+hh*.32,.07,.02,.055)
        b('limestone',xx,yy+.08,z-.045,ww*1.98,.17,.075)
        # tiny irregular ink line under sill
        b('darkwood',xx,yy+.075,z-.075,ww*1.86,.10,.032)
