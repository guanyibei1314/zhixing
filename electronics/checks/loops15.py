"""gate and sense loops: driver pin -> gate resistor -> gate pad -> nearest source pad -> return tap -> driver pin.
signed = shoelace area (as in the review), gross = sum of all enclosed pockets (crossings cannot cancel). L = image-plane estimate, calculated only.
usage: loops15.py BOARD"""
import sys,math,heapq,collections,io,contextlib
src=open('/home/claude/pcb-3253/review14/scripts/loops.py').read().split("J=[(")[0]; exec(src)
from shapely.geometry import LineString
from shapely.ops import unary_union,polygonize
NEW=b.FindFootprintByReference('R52') is not None
def pp(r,n,k=0): p=[q for q in pad(r,n)][k].GetPosition(); return (mm(p.x),mm(p.y))
def run(net,s,e=None,near=None):
    D,P=path(net,s)
    if e: h=endhit(D,*e); k=h[1] if h else min(D,key=lambda q:math.dist(q[0],pp(*e)))
    else: k=min((q for q in D if q[1]=='F.Cu'),key=lambda q:math.dist(q[0],near)+.02*D[q]) if any(q[1]=='F.Cu' for q in D) else max(D,key=D.get)
    t=trace(P,k); L=collections.Counter()
    for (u,_),(v,q) in zip(t,t[1:]): L[u[1] if u[1]==v[1] else 'via']+=math.dist(u[0],v[0]) if u[1]==v[1] else 1
    return [pp(*s)]+[q[0] for q,_ in t],dict(L),D[k]
def areas(c):
    q=[c[0]]+[a for a,z in zip(c[1:],c) if math.dist(a,z)>1e-4]; s=poly(q); U=unary_union(LineString(q+[q[0]])); return s,sum(f.area for f in polygonize(U))
u0=.4*math.pi     # nH/mm
def lself(w,t,h1,h2):   # one track between two planes, line-source image formula with GMD
    B=h1+h2+t; y=h1+t/2; r=.2235*(w+t); c=lambda x,a:math.cosh(math.pi*x/B)-math.cos(math.pi*a/B); return u0/(4*math.pi)*math.log(c(r,2*y)/c(r,0))
def lmut(d,t,h1,h2): B=h1+h2+t; y=h1+t/2; c=lambda x,a:math.cosh(math.pi*x/B)-math.cos(math.pi*a/B); return u0/(4*math.pi)*math.log(c(d,2*y)/c(d,0))
def lms(w,h): return u0/(2*math.pi)*math.log(8*h/w+w/(4*h)) # outer layer over one plane
def lnet(L,w): return sum(v*({'In5.Cu':lself(w,.035,.138,.2),'In3.Cu':lself(w,.035,.138,.2)}.get(k,lms(w,.203)) if k!='via' else .7) for k,v in L.items())
RES={}
for ph,qh,ql,gh,sh,gl,sp,sn,rh,rl in (('A','Q1','Q2','8','9','10','11','12','R52','R53'),('B','Q3','Q4','17','16','15','14','13','R54','R55'),('C','Q5','Q6','18','19','20','21','22','R56','R57')):
    for nm,g,q,gp,rp,ret,r_ in (('high','GH',qh,gh,sh,'PH_',rh),('low','GL',ql,gl,sp,'SP',rl)):
        if NEW: a,La,la=run('/%s%s'%(g,ph),('U1',gp),(r_,'1')); c,Lc,lc=run('/%s%s_G'%(g,ph),(r_,'2'),(q,'4')); a=a+[pp(r_,'1')]+c; la+=lc
        else: a,La,la=run('/%s%s'%(g,ph),('U1',gp),(q,'4')); Lc={}
        a.append(pp(q,'4')); S=min((pp(q,k) for k in '123'),key=lambda z:math.dist(z,pp(q,'4')))
        z,Lz,lz=run('/%s%s'%(ret,ph),('U1',rp),near=S); s,gr=areas(a+[S]+z[::-1]); LL=lnet(La,.3)+lnet(Lc,.3)+lnet(Lz,.3 if ret=='PH_' else .2)
        sh_=min(La.get('In5.Cu',0),Lz.get('In5.Cu',0))+min(La.get('In3.Cu',0),Lz.get('In3.Cu',0)) if NEW else 0; LL-=2*sh_*lmut(.5,.035,.138,.2)
        RES[ph,nm]=(la,lz,s,gr,LL); print('%s %-4s side: gate %.1f mm, return %.1f mm, area signed %.0f / gross %.0f mm2, L about %.0f nH  layers %s | %s'%(ph,nm,la,lz,s,gr,LL,{k:round(v,1) for k,v in La.items()},{k:round(v,1) for k,v in Lz.items()}))
    a,_,la=run('/SP'+ph,('U1',sp),near=pp({'A':'R3','B':'R4','C':'R5'}[ph],'1')); NT={'A':'NT1','B':'NT2','C':'NT3'}[ph]; c,_,lc=run('/SN'+ph,('U1',sn),(NT,'1')); s,gr=areas(a+c[::-1]); print('%s sense pair: %.1f / %.1f mm, area signed %.0f / gross %.0f mm2'%(ph,la,lc,s,gr)); RES[ph,'sense']=(s,gr)
bad=[k for k,v in RES.items() if (v[3] if len(v)>2 else v[1])>35.5]
print('loops15:','PASS' if not bad else 'FAIL %s'%bad); sys.exit(1 if bad else 0)
