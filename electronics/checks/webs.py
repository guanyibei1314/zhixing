"""narrowest copper webs, measured in the Gerbers on every copper layer. A web = copper that disappears when the shape is opened
with a disc of diameter w and that joins copper on both sides (or a dead-end sliver longer than 0.3 mm).
usage: webs.py GERBER_DIR [limit]  -> prints every web below 0.20 and fails below the limit (default 0.15)"""
import sys,glob,re,os
sys.argv_=list(sys.argv); D=sys.argv[1]; LIM_W=float(sys.argv[2]) if len(sys.argv)>2 else .15
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'c05_dfm.py')).read(); i=src.index('def polys(fn)'); j=src.index('def drills()')
import math,gerbonara as gn
from shapely.geometry import Polygon,MultiPolygon,Point
from shapely.ops import unary_union
from shapely import set_precision
exec(src[i:j])
def webs(U,w):
    out=[]
    for p in getattr(U,'geoms',[U]):
        if p.area<.05: continue
        O=p.buffer(-w/2,quad_segs=24).buffer(w/2,quad_segs=24).buffer(.002); R=p.difference(O)
        for r in getattr(R,'geoms',[R]):
            if r.is_empty or r.area<1e-5: continue
            t=r.buffer(.006).intersection(O); k=[q for q in getattr(t,'geoms',[t]) if q.area>1e-7]
            mr=r.minimum_rotated_rectangle; c=list(mr.exterior.coords) if mr.geom_type=='Polygon' else []; L=max([math.dist(a,b) for a,b in zip(c,c[1:])] or [0])
            if len(k)>=2 or L>.3+w: out.append((r.representative_point().x,r.representative_point().y,len(k)))
    return out
def ringwebs(U,w):
    """exact: distance between any two edges of the same piece of copper (hole to hole, hole to outline)"""
    from shapely import STRtree
    from shapely.geometry import LineString
    from shapely.ops import nearest_points
    out=[]
    for p in getattr(U,'geoms',[U]):
        R=[LineString(r.coords) for r in [p.exterior,*p.interiors] if len(r.coords)>3]; T=STRtree(R)
        A,B=T.query(R,predicate='dwithin',distance=w)
        for i,j in zip(A,B):
            if i<j:
                a,c=nearest_points(R[i],R[j]); mid=((a.x+c.x)/2,(a.y+c.y)/2)
                if R[i].distance(R[j])>1e-4: out.append((R[i].distance(R[j]),*mid))
    return sorted(out)
def layer(f):
    U=polys(f); W=[]; done=[]
    for d,x,y in ringwebs(U,.1995):
        if any(math.dist((x,y),q)<.15 for q in done): continue
        done.append((x,y)); W.append((round(d+.0005,3),round(x-100,2),round(-y-100,2),'web'))
    from shapely import STRtree
    from shapely.ops import nearest_points
    for w in (.03,.05,.07,.09,.11,.13,.146,.15,.16,.17,.18,.19,.1975):      # a pinch splits the eroded shape, even when an opening disc would still cover it
        for p in getattr(U,'geoms',[U]):
            if p.area<.05: continue
            E=p.buffer(-w/2,quad_segs=16); g=[e for e in getattr(E,'geoms',[E]) if not e.is_empty and e.area>1e-4]
            if len(g)<2: continue
            T=STRtree(g); A,B=T.query(g,predicate='dwithin',distance=w*1.05)
            for i,j in zip(A,B):
                if i<j:
                    a_,c_=nearest_points(g[i],g[j]); x,y=(a_.x+c_.x)/2,(a_.y+c_.y)/2
                    if any(math.dist((x,y),d)<.25 for d in done): continue
                    done.append((x,y)); W.append((w,round(x-100,2),round(-y-100,2),'web'))
    for w in (.05,.08,.10,.12,.13,.14,.146,.15,.16,.17,.18,.19,.197):
        for x,y,k in webs(U,w):
            if any(math.dist((x,y),d)<.25 for d in done): continue
            done.append((x,y)); W.append((w,round(x-100,2),round(-y-100,2),'web' if k>=2 else 'sliver'))
    return U,W
if __name__=='__main__':
    bad=0
    for f in sorted(glob.glob(D+'/*_Cu.g*')):
        nm=re.search(r'-(\w+)_Cu',f)[1]; U,W=layer(f); W.sort(); b=[x for x in W if x[0]<=LIM_W]; bad+=len(b)
        print('%-4s narrowest web: %s   under 0.20: %d   under %.2f: %d'%(nm,('under %.3f'%W[0][0]) if W else '>=0.197',len(W),LIM_W,len(b)))
        for x in W[:12 if '-v' in sys.argv else 4]: print('      <%.3f at (%.2f, %.2f) %s'%x)
    print('webs:','PASS' if not bad else 'FAIL %d'%bad); sys.exit(1 if bad else 0)
