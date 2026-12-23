"""Reusable two-level store: solid wooden stair treads, landing and guarded loft."""
import math
HEIGHT=2.7
STEPS=14
STEP=HEIGHT/STEPS
LENGTH=4.2
START=-2.20
END=START+LENGTH
LEFT=0.95
RIGHT=2.86

def loft(w,d,h,face,box,collide,surface):
    # All local measurements in metres; the same boxes generate physical and visual geometry.
    def solid(label,x0,x1,y0,y1,z0,z1,mat='timber_shade',walk=False):
        box(mat,(x0+x1)/2,(y0+y1)/2,z0,x1-x0,y1-y0,z1-z0)
        collide(('walk_surface_' if walk else '')+label,x0,x1,y0,y1,z0,z1)
        if walk:surface(x0,x1,y0,y1,z1)
    # A ceiling/floor slab with rectangular stairwell; upper platform wraps around it.
    solid('loft_main',-w/2+.24,LEFT,-d/2+.24,d/2-.24,HEIGHT-.15,HEIGHT,'timber',True)
    solid('loft_landing',LEFT,w/2-.24,END,d/2-.24,HEIGHT-.15,HEIGHT,'timber',True)
    # Stair treads each have a visible riser and a matched AABB.
    for i in range(STEPS):
        y0=START+i*LENGTH/STEPS;y1=START+(i+1)*LENGTH/STEPS
        z=(i+1)*STEP
        solid('stair_%02d'%i,LEFT,RIGHT,y0,y1,0,z,'timber_shade',True)
        face('timber',[(LEFT,y0,z+.002),(RIGHT,y0,z+.002),(RIGHT,y1,z+.002),(LEFT,y1,z+.002)],scale=1.3)
    # Guard the edge of the opening; leave the rear landing unobstructed.
    y0=-d/2+.24;y1=END-.05
    collide('loft_guard',LEFT-.075,LEFT+.075,y0,y1,HEIGHT,HEIGHT+.99)
    box('timber_shade',LEFT,(y0+y1)/2,HEIGHT+.90,.15,y1-y0,.09)
    for i in range(10):
        y=y0+.08+(y1-y0-.16)*i/9
        box('timber_shade',LEFT,y,HEIGHT,.095,.095,.90)
    box('timber_shade',LEFT,(y0+y1)/2,HEIGHT+.12,.095,y1-y0,.10)
    # Solid upper walls, ceiling and front interior finish. Exterior facade remains unchanged.
    z0=HEIGHT;z1=h-.08
    for side in (-1,1):
        x=side*(w/2-.25)
        face('interior_plaster',[(x,-d/2+.25,z0),(x,d/2-.25,z0),(x,d/2-.25,z1),(x,-d/2+.25,z1)],scale=2.5)
    for side in (-1,1):
        y=side*(d/2-.25)
        face('interior_plaster',[(-w/2+.25,y,z0),(w/2-.25,y,z0),(w/2-.25,y,z1),(-w/2+.25,y,z1)],scale=2.5)
    face('timber_shade',[(-w/2+.24,-d/2+.24,z1),(w/2-.24,-d/2+.24,z1),(w/2-.24,d/2-.24,z1),(-w/2+.24,d/2-.24,z1)],scale=2)
    for y in [-1.6,0,1.6]:
        box('timber_shade',0,y,z1-.18,w-.5,.16,.18)
    # A genuine upstairs room with bed, trunk and rug; open route from landing.
    solid('bed',-w/2+.35,-w/2+1.65,-d/2+.4,-d/2+2.55,HEIGHT,HEIGHT+.50,'timber_shade')
    box('cloth_cream',-w/2+1.,-d/2+1.475,HEIGHT+.50,1.20,2.0,.13)
    x=-w/2+1.;y=-d/2+1.72;z=HEIGHT+.68
    box('cloth_red',x,y,HEIGHT+.63,1.15,1.35,.055)
    face('loft_quilt',[(x-.575,y-.675,z+.008),(x+.575,y-.675,z+.008),(x+.575,y+.675,z+.008),(x-.575,y+.675,z+.008)],[(0,0),(1,0),(1,1),(0,1)])
    # Pillow and thick folded linen atop bed.
    box('cloth_cream',x,-d/2+.68,HEIGHT+.64,.80,.36,.15)
    y=-d/2+.68
    face('loft_linen',[(x-.40,y-.18,HEIGHT+.795),(x+.40,y-.18,HEIGHT+.795),(x+.40,y+.18,HEIGHT+.795),(x-.40,y+.18,HEIGHT+.795)],[(0,0),(1,0),(1,1),(0,1)])
    # Framed painted casement (closed, non-transparent); daylight is illustrated.
    yy=-d/2+.265
    x0=-1.38;x1=.25;z0=HEIGHT+1.05;z1=HEIGHT+2.55
    box('timber_shade',(x0+x1)/2,yy-.018,z0-.08,x1-x0+.18,.10,z1-z0+.16)
    face('loft_window',[(x0,yy+.041,z0),(x1,yy+.041,z0),(x1,yy+.041,z1),(x0,yy+.041,z1)],[(0,0),(1,0),(1,1),(0,1)])
    box('timber',(x0+x1)/2,yy+.04,z0-.09,x1-x0+.24,.25,.085)
    # Thin warm painted sunlight shape on the wooden floor.
    face('timber',[(x0,yy+.15,HEIGHT+.011),(x1,yy+.15,HEIGHT+.011),(.5,-.35,HEIGHT+.011),(-.95,-.35,HEIGHT+.011)],[(0,0),(1,0),(1,1),(0,1)])
    solid('trunk',-w/2+.35,-w/2+1.55,d/2-1.0,d/2-.35,HEIGHT,HEIGHT+.62,'timber')
    yy=d/2-1.012
    face('loft_chest',[(-w/2+.35,yy,HEIGHT),(-w/2+1.55,yy,HEIGHT),(-w/2+1.55,yy,HEIGHT+.62),(-w/2+.35,yy,HEIGHT+.62)],[(0,0),(1,0),(1,1),(0,1)])
    face('rug_art',[(-.85,-.95,HEIGHT+.006),(.55,-.95,HEIGHT+.006),(.55,.95,HEIGHT+.006),(-.85,.95,HEIGHT+.006)],[(0,0),(1,0),(1,1),(0,1)])
