"""Reusable, ground-floor room furniture built in a house's local coordinates.
The caller supplies face/box/collision callbacks with the same local transform.
No dependence on Blender or world coordinates; furniture blockers are registered
at generation time from their actual dimensions.
"""
def furnish(kind,w,d,face,box,collide,round_prop,upper_floor=False):
    def contact(x,y,width,depth):
        # Paint broad contact shades directly on the floor, no postprocessing.
        shade='terracotta_deep' if kind=='kitchen' else 'timber_deep'
        xa=max(-w/2+.27,x-width/2-.12);xb=min(w/2-.27,x+width/2+.13)
        ya=max(-d/2+.25,y-depth/2-.15);yb=min(d/2-.27,y+depth/2+.10)
        face(shade,[(xa,ya,.035),(xb,ya,.035),(xb,yb,.035),(xa,yb,.035)],scale=1.7)
    def solid(label,x,y,z,width,depth,height,mat='timber_shade'):
        contact(x,y,width,depth)
        box(mat,x,y,z,width,depth,height)
        collide(label,x-width/2,x+width/2,y-depth/2,y+depth/2,z,z+height)
    def prop_front(label,x,y,z,width,depth,height,front):
        solid(label,x,y,z,width,depth,height)
        yy=y-depth/2-.012
        face(front,[(x-width/2,yy,z),(x+width/2,yy,z),(x+width/2,yy,z+height),(x-width/2,yy,z+height)],[(0,0),(1,0),(1,1),(0,1)])
    def floor_art(mat,x,y,width,depth,z=.045):
        face(mat,[(x-width/2,y-depth/2,z),(x+width/2,y-depth/2,z),(x+width/2,y+depth/2,z),(x-width/2,y+depth/2,z)],[(0,0),(1,0),(1,1),(0,1)])
    if kind=='basic':
        solid('crate_left',-w/2+.65,d/2-.65,.05,1.,.95,.8)
        solid('crate_right',w/2-.55,d/2-.9,.05,.8,1.15,.84)
        return
    # Furnishings kept at side/back edges; entrance and center remain clear.
    prop_front('cupboard',-w/2+1.12,d/2-.53,.06,1.68,.64,2.18,'cupboard_art')
    if kind=='kitchen':
        prop_front('hearth',w/2-1.30,d/2-.62,.055,1.84,.77,1.78,'hearth_art')
        # Mantel slab, chimney hood and actual table/legs.
        box('timber_shade',w/2-1.30,d/2-.76,1.80,2.02,.92,.11)
        box('interior_plaster',w/2-1.30,d/2-.54,1.92,1.30,.64,.99)
        x,y=-w/2+.90,.08
        box('timber',x,y,.85,1.38,1.78,.13)
        for sx in [-1,1]:
            for sy in [-1,1]:
                box('timber_shade',x+sx*.56,y+sy*.74,.05,.13,.13,.80)
        collide('table',x-.69,x+.69,y-.89,y+.89,.04,.98)
        contact(x,y,1.38,1.78)
        # Earthenware, ceramic pitcher, plate on the table.
        round_prop('stone_edge',(x-.20,y-.23,.98),(x-.20,y-.23,1.02),.12,.17)
        cx,cy=x+.36,y+.30
        round_prop('brick',(cx,cy,.98),(cx,cy,1.15),.085,.125)
        round_prop('brick',(cx,cy,1.15),(cx,cy,1.26),.125,.065)
        round_prop('stone_edge',(cx,cy,1.26),(cx,cy,1.29),.066,.082)
        floor_art('rug_art',.55,-.03,1.68,2.45)
    elif kind=='workshop':
        # Workbench, cabinet, wooden stools and spare crates; leave central route open.
        solid('workbench',w/2-.65,.30,.05,.92,2.50,.90,'timber_shade')
        box('timber',w/2-.65,.30,.95,1.02,2.60,.10)
        for sy in (-.60,.25,.93):
            box('timber_deep',w/2-.65,.30+sy,1.055,.45,.32,.13)
        solid('tool_chest',w/2-.74,d/2-.69,.05,1.03,.82,.70,'timber')
        solid('stool',-w/2+.92,-.50,.05,.62,.62,.55,'timber')
        solid('crate',-w/2+.70,1.00,.05,.84,.83,.68,'timber_shade')
        floor_art('rug_art',.05,.10,1.35,2.15)
    elif kind=='store':
        if not upper_floor:solid('crate_a',w/2-.74,d/2-.75,.05,.93,.95,.74)
        if not upper_floor:solid('crate_b',w/2-.72,d/2-1.8,.05,.86,.83,.62)
        # Painted low shelf, separate box collision only at the ground.
        x=-w/2+.61;y=.0
        solid('stock_shelf',x,y,.05,.71,1.8,.95)
        for sy in [-.55,.02,.56]:
            round_prop('brick',(x,y+sy,1.01),(x,y+sy,1.17),.10,.14)
            round_prop('stone_edge',(x,y+sy,1.17),(x,y+sy,1.23),.14,.085)
        floor_art('rug_art',.40,.0,1.25,2.23)
    else:
        raise ValueError(f'Unsupported room preset: {kind}')
