"""DFM on the fabrication files: spacing incl. same-net, width, drills, rings, edge. usage: c05_dfm.py GERBER_DIR"""
import sys,glob,re,math,json
import gerbonara as gn
from shapely.geometry import Polygon,Point,LineString,MultiPolygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
d=sys.argv[1]
LIM=dict(space=.15,width=.15,hole=.15,holehole=.2,ring=.10,ring_pth=.254,edge=.2,via2track=.2,pth2track=.28)  # JLCPCB capabilities page, 2 oz multilayer
fails=[];out=[]
def polys(fn):
    # gerbonara 1.6.3 draws a rotated Rectangle axis-parallel (sign slip in to_arc_poly); use the true corners
    import gerbonara.graphic_primitives as gp_
    def tap(r):
        s_,c_=math.sin(r.rotation),math.cos(r.rotation)
        return gp_.ArcPoly([(r.x+u*r.w/2*c_-v*r.h/2*s_, r.y+u*r.w/2*s_+v*r.h/2*c_) for u,v in((-1,-1),(-1,1),(1,1),(1,-1))],polarity_dark=r.polarity_dark)
    gp_.Rectangle.to_arc_poly=tap
    g=gn.rs274x.GerberFile.open(fn); P=[];N=[]
    for o in g.objects:
        for pr in o.to_primitives(unit=gn.utils.MM):
            a=pr.to_arc_poly(); q=[]
            pp=a.approximate_arcs(max_error=.004).outline if hasattr(a,'approximate_arcs') else a.outline
            if len(pp)<3: continue
            s=Polygon(pp).buffer(0); 
            if s.is_empty: continue
            (P if pr.polarity_dark else N).append(s)
    u=unary_union(P)
    return u.difference(unary_union(N)) if N else u
def drills():
    H=[]
    for f in sorted(glob.glob(d+'/*.drl')):
        T={};t=None; pl='NPTH' not in f
        for l in open(f):
            m=re.match(r'T(\d+)C([\d.]+)',l)
            if m: T[m[1]]=float(m[2]); continue
            m=re.match(r'T(\d+)\s*$',l)
            if m: t=m[1]; continue
            m=re.match(r'X(-?[\d.]+)Y(-?[\d.]+)(G85)?',l)
            if m: H.append((float(m[1]),float(m[2]),T[t],pl))
    return H
H=drills(); print('holes',len(H),'sizes',sorted({h[2] for h in H}))
mn=min(h[2] for h in H); out.append(('min hole',mn,LIM['hole'])); 
if mn<LIM['hole']: fails.append('hole %.2f'%mn)
hh=1e9
for i,a in enumerate(H):
    for b in H[i+1:]:
        q=math.hypot(a[0]-b[0],a[1]-b[1])-(a[2]+b[2])/2
        if q<hh: hh=q
        if q<LIM['holehole']-1e-3: fails.append('hole-hole %.3f at %.2f,%.2f'%(q,a[0],a[1]))
out.append(('hole to hole',round(hh,3),LIM['holehole']))
edge=[f for f in glob.glob(d+'/*') if 'Edge_Cuts' in f][0]
import itertools
eg=gn.rs274x.GerberFile.open(edge); (x0,y0),(x1,y1)=eg.bounding_box(unit=gn.utils.MM); cx,cy=(x0+x1)/2,(y0+y1)/2; R=(x1-x0)/2-.05; out.append(('outline dia',round(2*R,3),None))
for f in sorted(glob.glob(d+'/*_Cu.g*')):
    nm=re.search(r'-(\w+)_Cu',f)[1]; U=polys(f); G=list(U.geoms) if isinstance(U,MultiPolygon) else [U]
    # gaps between separate islands (any net) and slits inside one piece (same net)
    g=LIM['space']; T=STRtree(G); m=1e9
    for i,p in enumerate(G):
        for j in T.query(p.buffer(g+.1)):
            if j<=i: continue
            q=p.distance(G[j]); m=min(m,q)
            if q<g-.004: fails.append('%s gap %.3f near %.1f,%.1f'%(nm,q,*p.representative_point().coords[0]))
    closed=U.buffer(g/2-.004,join_style=1).buffer(-(g/2-.004),join_style=1).difference(U.buffer(.002)); sl=[s for s in (closed.geoms if hasattr(closed,'geoms') else [closed]) if s.area>.004]
    for s in sl: fails.append('%s slit <%.2f area %.4f at %.2f,%.2f'%(nm,g,s.area,s.centroid.x,s.centroid.y))
    w=LIM['width']; op=U.difference(U.buffer(-(w/2-.004)).buffer(w/2-.002)); th=[s for s in (op.geoms if hasattr(op,'geoms') else [op]) if s.area>.01 and s.minimum_rotated_rectangle.length>.9]
    for s in th: fails.append('%s copper thinner than %.2f at %.2f,%.2f'%(nm,w,s.centroid.x,s.centroid.y))
    ed=min(R-max(math.hypot(x-cx,y-cy) for x,y in p.exterior.coords) for p in G); out.append((nm+' copper to edge',round(ed,3),LIM['edge']))
    if ed<LIM['edge']: fails.append('%s edge %.3f'%(nm,ed))
    # annular ring and hole-to-foreign copper
    ring=1e9;h2c=1e9
    for x,y,D,pl in H:
        c=Point(x,y); on=[G[i] for i in T.query(c) if G[i].contains(c)] or [p for p in (G[i] for i in T.query(c.buffer(D/2+.3))) if p.distance(c)<1e-6]
        if on:
            r=on[0].exterior.distance(c)-D/2
            for hl in on[0].interiors: r=min(r,hl.distance(c)-D/2)
            lim=LIM['ring'] if D<.5 else LIM['ring_pth']
            ring=min(ring,r)
            if r<lim-.004: fails.append('%s ring %.3f hole %.2f at %.2f,%.2f'%(nm,r,D,x,y))
        for i in T.query(c.buffer(D/2+.5)):
            if on and G[i] is on[0]: continue
            q=G[i].distance(c)-D/2; h2c=min(h2c,q)
            lim=LIM['via2track'] if D<.5 else LIM['pth2track'] if pl else .2
            if q<lim-.004: fails.append('%s hole-copper %.3f at %.2f,%.2f'%(nm,q,x,y))
    out.append((nm+' island gap / ring / hole-copper',(round(m,3),round(ring,3),round(h2c,3)),(g,LIM['ring'],LIM['via2track'])))
for o in out: print('  %-40s %s  limit %s'%o)
print('c05_dfm:','PASS' if not fails else 'FAIL %d'%len(fails))
for f in fails[:25]: print('   -',f)
sys.exit(1 if fails else 0)
