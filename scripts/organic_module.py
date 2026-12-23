"""Small deterministic silhouette primitives for traditional-animation scenery."""
import hashlib, math, random

def seeded(seed, key):
    value=hashlib.sha256(f"{seed}:{key}".encode()).digest()
    return random.Random(int.from_bytes(value[:8],'big'))

def roof(f,q,tube,w,d,h,ridge,damage,seed,key):
    """Continuous curved roof strips, broken edge and hand-inked timber.
    Coordinates are local to the house; decorative only, above player height."""
    r=seeded(seed,key)
    n=12;e=.38
    xs=[-w/2-e+i*(w+2*e)/n for i in range(n+1)]
    ridges=[ridge+.065*math.sin(i*.65)+r.uniform(-.025,.025) for i in range(n+1)]
    for side in (-1,1):
        edges=[h+.10+.048*math.sin(i*.85+side)+r.uniform(-.035,.035) for i in range(n+1)]
        ys=[side*(d/2+e+r.uniform(-.045,.045)) for _ in xs]
        def p(i,t):
            z=edges[i]+(ridges[i]-edges[i])*t-.14*math.sin(math.pi*t)
            return (xs[i],ys[i]*(1-t),z)
        def panel(i,t0,t1,m):
            f(m,[p(i,t0),p(i+1,t0),p(i+1,t1),p(i,t1)],
              [(xs[i]/2.0,t0*d/4),(xs[i+1]/2,t0*d/4),(xs[i+1]/2,t1*d/4),(xs[i]/2,t1*d/4)])
        for i in range(n):
            broken=damage and side==-1 and 2<=i<=5
            m='slate_shade' if side==1 else 'slate'
            if broken:
                t=[.26,.39,.19,.32][i-2]
                panel(i,0,t,m)
                # exposed rafter follows the roof curve, not a floating diagonal
                for a,b in [(0,.5),(.5,1)]:
                    tube('timber_shade',q(*p(i,a)),q(*p(i,b)),.055,.046,5)
                panel(i,.83,1,m)
            else:
                for a,b in [(0,.33),(.33,.66),(.66,1)]:panel(i,a,b,m)
            a,b=p(i,0),p(i+1,0)
            f('darkwood',[a,b,(b[0],b[1],b[2]-.09),(a[0],a[1],a[2]-.09)])
            f('timber_shade',[(a[0],a[1],a[2]-.09),(b[0],b[1],b[2]-.09),(b[0],b[1],b[2]-.16),(a[0],a[1],a[2]-.16)])
    for i in range(n):
        tube('slate_shade',q(xs[i],0,ridges[i]),q(xs[i+1],0,ridges[i+1]),.092,.092,7)

def bent_trunk(tube,x,y,s,seed):
    r=seeded(seed,f"tree:{x}:{y}")
    points=[(x,y,.04),(x-.11*s,y+.07*s,.9*s),(x+.10*s,y-.12*s,1.8*s),(x+.19*s,y+.06*s,2.95*s)]
    radii=[.30,.24,.19,.14]
    for i in range(3):tube('timber_shade',points[i],points[i+1],radii[i]*s,radii[i+1]*s,9)
    for k in range(5):
        a=k*math.tau/5+r.uniform(-.2,.2)
        tube('timber_shade',points[0],(x+math.cos(a)*.37*s,y+math.sin(a)*.37*s,.045),.13*s,.035*s,6)
    return points[-1]
