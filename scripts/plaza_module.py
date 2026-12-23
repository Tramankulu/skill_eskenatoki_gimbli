"""Reusable public-square props; all measurements are in Blender metres."""
import math

def place_plaza(props,face,box,tube,collider,ink_path=None):
    def ring(x,y,r,z,n=24):
        return [(x+math.cos(i*math.tau/n)*r,y+math.sin(i*math.tau/n)*r,z) for i in range(n)]
    def fountain(x,y,s):
        # A masonry basin with a painted blue water plane and central column.
        rings=[ring(x,y,r*s,z*s) for r,z in [(1.26,.04),(1.30,.16),(1.28,.51),(1.39,.58),(1.38,.67),(1.11,.67),(1.09,.48)]]
        for k in range(len(rings)-1):
            for i in range(24):
                j=(i+1)%24
                mat=('limestone' if i<12 else 'limestone_shade') if k<3 else 'stone_edge' if k<5 else 'limestone_shade'
                face(mat,[rings[k][i],rings[k][j],rings[k+1][j],rings[k+1][i]],scale=.85)
        if ink_path:
            for k in (3,4,5):ink_path(rings[k],'detail',True)
        face('water_deep',ring(x,y,1.08*s,.49*s))
        for r in [.43,.76,.98]:
            a,b=ring(x,y,r*s,.496*s),ring(x,y,(r+.018)*s,.496*s)
            for i in range(24):
                if (i+int(r*100))%4==0:continue
                j=(i+1)%24;face('water_ripple',[a[i],a[j],b[j],b[i]])
        for r1,r2,z1,z2,mat in [(.42,.34,.48,.65,'stone'),(.27,.20,.65,1.48,'limestone'),(.24,.38,1.48,1.57,'stone_edge'),(.38,.31,1.57,1.67,'limestone_shade'),(.17,.11,1.67,1.90,'stone'),(.13,.05,1.90,2.0,'stone_edge')]:
            tube(mat,(x,y,z1*s),(x,y,z2*s),r1*s,r2*s,16)
        # Square collider is conservative around rounded basin.
        r=1.39*s;collider('fountain',(x-r,y-r,0),(x+r,y+r,.68*s))
    def bench(x,y,rot,s):
        ca,sa=round(math.cos(math.radians(rot))),round(math.sin(math.radians(rot)))
        def b(m,a,b,z,w,d,h,coll=False,label='bench'):
            xx=x+a*ca-b*sa;yy=y+a*sa+b*ca
            box(m,xx,yy,z*s,w*s if ca else d*s,d*s if ca else w*s,h*s,coll,label)
        b('timber',0,0,.42,1.8,.47,.10,True,'plaza_bench')
        for u in [-.63,.63]:
            b('stone_shade',u,0,.04,.22,.38,.38,True,'bench_leg')
            b('darkwood',u,.19,.52,.09,.09,.38)
        for z in [.65,.89]:b('timber_shade',0,.22,z,1.8,.085,.14)
    def market(x,y,rot,s):
        ca,sa=round(math.cos(math.radians(rot))),round(math.sin(math.radians(rot)))
        def q(a,b,c):return(x+(a*ca-b*sa)*s,y+(a*sa+b*ca)*s,c*s)
        def b(m,a,b,z,w,d,h,coll=False,label='market'):
            xx,yy,zz=q(a,b,z);box(m,xx,yy,zz,w*s if ca else d*s,d*s if ca else w*s,h*s,coll,label)
        b('timber_shade',0,0,.04,2.12,.86,.75,True,'market_counter')
        b('timber',0,0,.79,2.32,1.04,.10)
        for u in [-1.03,1.03]:
            for v in [-.40,.40]:b('darkwood',u,v,.04,.085,.085,2.15,True,'market_post')
        for i in range(8):
            a=-1.24+i*.31;b1=a+.31;m='cloth_red' if i%2==0 else 'cloth_cream'
            face(m,[q(a,-.75,2.04),q(b1,-.75,2.04),q(b1,.55,2.32),q(a,.55,2.32)])
            face(m,[q(a,-.75,2.04),q(b1,-.75,2.04),q(b1,-.75,1.93),q((a+b1)/2,-.75,1.88),q(a,-.75,1.93)])
        for u in [-.72,.04,.72]:
            b('timber',u,0,.90,.48,.44,.19)
            for i in range(3):
                xx,yy,zz=q(u-.12+.12*i,-.05,1.13)
                tube('fruit_gold' if i%2 else 'fruit_red',(xx,yy,zz-.05*s),(xx,yy,zz+.05*s),.07*s,.055*s,8)
    for p in props.get('fountains',[]):fountain(*p)
    for p in props.get('benches',[]):bench(*p)
    for p in props.get('market_stalls',[]):market(*p)
