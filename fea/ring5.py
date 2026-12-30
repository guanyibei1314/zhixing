"""3D ring gears by layered C3D10 (2D gmsh mesh extruded, each prism cut into 3 tets), 90 deg cyclic window -22.5..67.5 deg, real filleted tooth spaces round the loaded tooth, smooth root circle elsewhere."""
import numpy as np,gmsh,sys,argparse,scipy.sparse as sp,shapely.geometry as sg,shapely.ops as so,pfe,time
from math import *
from fe import mises,principal,gci
ap=argparse.ArgumentParser();A=ap.add_argument
A('job');A('--ring',type=int,default=2);A('--h',type=float,default=.08);A('--T',type=float,default=140);A('--phi',type=float,default=0.,help='loaded tooth angle');A('--sup',default='bond',choices=['bond','keys','flange']);A('--nk',type=int,default=2);A('--play',type=float,default=.05);A('--rplay',type=float,default=.025);A('--lay',type=int,default=1);A('--dir',type=int,default=1);A('--keys',type=int,default=1);A('--od',type=float,default=69.2);A('--khb',type=float,default=1.);A('--kr',type=float,default=2e4);A('--hous',type=float,default=0.,help='outer radius of an aluminium shell bonded round the ring');A('--ehf',type=float,default=.75);A('--gf',type=float,default=0.,help='film shear modulus: ring and shell joined by an elastic film');A('--ts',type=float,default=.015);A('--tr',type=float,default=.115);A('--fr',type=float,default=.3)
a=ap.parse_args(); AL=radians(20); inv=lambda t:tan(t)-t
if a.ring==2: m,z,x,rt,rf,rho,b,rload=.8,79,.392,31.115,32.915,.25,10.5,31.75; Ft=a.T*1e3/4/5.6470588/6.8; aw=acos(48*.4*cos(AL)/19.5); zl=(44.6,55.1)
else: m,z,x,rt,rf,rho,b,rload=.5,75,.45,18.475,19.6,.16,7.,18.87; Ft=a.T*1e3/(75/17+1)/5.6470588/.97/4/4.25; aw=acos(23*.5*cos(AL)/11.7); zl=(26.8,33.8)
Fn=Ft/cos(aw)
rp=m*z/2; rb=rp*cos(AL); half=(pi/4+x*tan(AL))*m/rp; psi=lambda r:half+inv(AL)-inv(acos(min(1,rb/r)))
kt=round(radians(a.phi)/(2*pi/z)-.5); phi=(kt+.5)*2*pi/z      # tooth centre
def space(k):
    R=np.linspace(rt-.4*m,rf,40); c=k*2*pi/z; L=[(r*cos(c+psi(max(r,rb))),r*sin(c+psi(max(r,rb)))) for r in R]; T=np.linspace(psi(rf),-psi(rf),12)[1:-1]
    P=sg.Polygon(L+[(rf*cos(c+t),rf*sin(c+t)) for t in T]+[(r*cos(c-psi(max(r,rb))),r*sin(c-psi(max(r,rb)))) for r in R[::-1]]); return P.buffer(-rho,quad_segs=12).buffer(rho,quad_segs=12)
C=lambda r:sg.Point(0,0).buffer(r,quad_segs=400)
th0,th1=radians(-22.5),radians(67.5); W=sg.Polygon([(0,0)]+[(60*cos(t),60*sin(t)) for t in np.linspace(th0,th1,40)])
nT=3; tw=sg.Polygon([(0,0)]+[(60*cos(t),60*sin(t)) for t in np.linspace(phi-(nT+.5)*2*pi/z,phi+(nT+.5)*2*pi/z,20)])
hol=so.unary_union([C(rt)]+[space(k) for k in range(kt-nT,kt+nT+2)]).intersection(tw).union(C(rf).difference(tw))
Ri=a.od/2 if a.ring==2 else 20.8
dom={'base':C(Ri).difference(hol).intersection(W)}
if a.ring==2 and a.keys:
    kk=so.unary_union([sg.Point(34.1*cos(t),34.1*sin(t)).buffer(1.95,quad_segs=24) for t in(0,pi/4)]); full=C(Ri).union(kk)
    if a.fr>0: full=full.buffer(a.fr,quad_segs=8).buffer(-a.fr,quad_segs=8)
    dom['key']=full.difference(C(Ri)).intersection(W)
    lay=[44,44.8,46,47.4,48.8,50.2,51.4,52.8,54.2,55.2,56]; use=dict(base=(44,56),key=(44,50.2))
elif a.ring==2:
    lay=[44,44.8,46,47.4,48.8,50.2,51.4,52.8,54.2,55.2,56]; use=dict(base=(44,56))
    if a.hous: lay=[42]+lay+[58,60]; dom['hous']=C(a.hous).difference(C(Ri)).intersection(W); use['hous']=(42,60)
else:
    dom['fl']=C(26).difference(C(Ri)).intersection(W); lay=[26.3,26.9,28,29.2,30.4,31.6,32.8,33.8,34.6,35.8,37]; use=dict(base=(26.3,37),fl=(34.6,37))
if a.lay>1: lay=sorted(set(np.concatenate([np.linspace(p,q,a.lay+1) for p,q in zip(lay[:-1],lay[1:])]).round(4).tolist()))
g=gmsh; g.initialize(); g.option.setNumber('General.Verbosity',0); g.model.add('r'); o=g.model.occ; pc={}
def pt(p):
    k=(round(p[0],4),round(p[1],4))
    if k not in pc: pc[k]=o.addPoint(*k,0)
    return pc[k]
def poly(P):
    import shapely; P=P.buffer(-.003,join_style='mitre').buffer(.003,join_style='mitre') if P.area>5 and P is dom.get('base') else P; P=shapely.set_precision(P.simplify(.0012),1e-4); out=[]
    for G in (P.geoms if hasattr(P,'geoms') else [P]):
        if G.area<1e-5: continue
        L=[]
        for co in [G.exterior.coords]+[i.coords for i in G.interiors]:
            q=[]; 
            for c in co[:-1]:
                p=pt(c)
                if not q or q[-1]!=p: q.append(p)
            if q[0]==q[-1]: q=q[:-1]
            L.append(o.addCurveLoop([o.addLine(q[i],q[(i+1)%len(q)]) for i in range(len(q))]))
        out.append(o.addPlaneSurface(L))
    return out
S0={k:poly(v) for k,v in dom.items()}; allS=[(2,t) for v in S0.values() for t in v]; _,mp=o.fragment(allS,[]) if len(allS)>1 else (0,[allS]); o.synchronize(); own={};i=0
for k,v in S0.items():
    for _ in v:
        for d,t in mp[i]: own.setdefault(t,k)
        i+=1
lo=[];hi=[]
for d,t in g.model.getEntities(1):
    q=np.array(g.model.getBoundary([(1,t)],oriented=False))[:,1]; P=np.array([g.model.getValue(0,p,[]) for p in q]); an=np.arctan2(P[:,1],P[:,0])
    if np.abs(an-th0).max()*34<3e-4: lo.append((t,P.mean(0)))
    if np.abs(an-th1).max()*34<3e-4: hi.append((t,P.mean(0)))
rot=lambda p:np.array([-p[1],p[0],0]); assert len(lo)==len(hi),(len(lo),len(hi))
for t,p in lo: mt=min(hi,key=lambda q:np.linalg.norm(q[1]-rot(p))); g.model.mesh.setPeriodic(1,[mt[0]],[t],[0,-1,0,0,1,0,0,0,0,0,1,0,0,0,0,1])
rc=(rf-.12,phi)
def sz(d,t,X,Y,Z,lc):
    r=hypot(X,Y); an=atan2(Y,X); u=min(hypot(r-(rf-.15),r*(an-phi)-s*.62*m*.95) for s in(1,-1)); v=a.h+.45*max(0,u-.25)
    if a.ring==2 and a.keys:
        for c in(0,pi/4): v=min(v,max(1.8*a.h,.12)+.5*max(0,hypot(abs(r*(an-c))-2.1,r-34.65)-.35))
    if a.ring==1: v=min(v,max(1.6*a.h,.12)+.4*max(0,abs(r-20.8)-.15+.35*abs(r*(an-phi))))
    return float(np.clip(v,a.h,1.2))
g.model.mesh.setSizeCallback(sz)
for k,v in(('Mesh.MeshSizeExtendFromBoundary',0),('Mesh.MeshSizeFromPoints',0),('Mesh.MeshSizeFromCurvature',0)): g.option.setNumber(k,v)
g.model.mesh.generate(2); nt,cc,_=g.model.mesh.getNodes(); X2=np.zeros((int(nt.max())+1,2)); X2[nt.astype(int)]=cc.reshape(-1,3)[:,:2]; T2={}
for d,t in g.model.getEntities(2):
    et,_,en=g.model.mesh.getElements(2,t); q=np.vstack([e.reshape(-1,3) for y,e in zip(et,en) if y==2]).astype(int); T2.setdefault(own[t],[]).append(q)
g.finalize(); T2={k:np.vstack(v) for k,v in T2.items()}; n2=len(X2); L=np.array(lay); nl=len(L)
corner=lambda n,l:n+n2*l; tets=[]
kk_=np.arange(n2,dtype=float); a2=np.arctan2(X2[:,1],X2[:,0]); R2=np.hypot(X2[:,0],X2[:,1]); l2=np.where((np.abs(a2-th0)*R2<3e-4)&(R2>1))[0]; h2=np.where((np.abs(a2-th1)*R2<3e-4)&(R2>1))[0]
from scipy.spatial import cKDTree
d_,i_=cKDTree(X2[h2]).query(np.c_[-X2[l2,1],X2[l2,0]]); assert d_.max()<1e-3; kk_[h2[i_]]=l2+.5
for k,q in T2.items():
    q=np.take_along_axis(q,np.argsort(kk_[q],1),1); z0,z1=use[k]
    for l in range(nl-1):
        if L[l]<z0-1e-6 or L[l+1]>z1+1e-6: continue
        A0,B0,C0=(corner(q[:,i],l) for i in range(3)); A1,B1,C1=(corner(q[:,i],l+1) for i in range(3))
        tets+=[np.c_[A0,B0,C0,C1],np.c_[A0,B0,B1,C1],np.c_[A0,A1,B1,C1]]
isH=np.concatenate([np.zeros(0)]+[[]]) if False else None
Q=np.vstack(tets); XC=np.c_[np.tile(X2,(nl,1)),np.repeat(L,n2)]; p=XC[Q]; v=np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),p[:,3]-p[:,0]); Q[v<0]=Q[v<0][:,[0,2,1,3]]; Vt=np.abs(v).sum()/6
E_=np.sort(np.vstack([Q[:,[i,j]] for i,j in pfe.ED]),1); ue,ie=np.unique(E_,axis=0,return_inverse=True); ie=ie.ravel(); xs=np.vstack([XC,(XC[ue[:,0]]+XC[ue[:,1]])/2]); q10=np.c_[Q,(ie+len(XC)).reshape(6,-1).T]
un,iv=np.unique(q10,return_inverse=True); q10=iv.reshape(-1,10); xs=xs[un]; nd=3*len(xs); r=np.hypot(xs[:,0],xs[:,1]); an=np.arctan2(xs[:,1],xs[:,0]); print(a.job,'nodes',len(xs),'tets',len(q10),'volume/window %.1f mm3'%Vt,flush=True)
cq_=xs[q10[:,:4]].mean(1); hs_=np.hypot(cq_[:,0],cq_[:,1])>Ri-1e-3 if a.hous else np.zeros(len(q10),bool); qs=q10[~hs_]
FP=None
if a.gf:
    sh=np.intersect1d(np.unique(qs),np.unique(q10[hs_])); n0=len(xs); mpn=np.arange(n0); mpn[sh]=n0+np.arange(len(sh)); q10[hs_]=mpn[q10[hs_]]; xs=np.vstack([xs,xs[sh]]); nd=3*len(xs); r=np.hypot(xs[:,0],xs[:,1]); an=np.arctan2(xs[:,1],xs[:,0]); FP=(sh,mpn[sh])
K=pfe.assemble(xs,[(qs,206000.,.3)]+([(q10[hs_],71700*a.ehf,.33)] if a.hous else []))
# --- faces lumped areas on a given test
fc=np.vstack([q10[:,c] for c in([0,1,2,4,5,6],[0,3,1,7,8,4],[1,3,2,8,9,5],[2,3,0,9,7,6])])
def area(test):
    T=fc[test(xs[fc[:,:3]]).all(1)]; Y=xs[T[:,:3]]; ar=np.linalg.norm(np.cross(Y[:,1]-Y[:,0],Y[:,2]-Y[:,0]),axis=1)/2; w=np.zeros(len(xs))
    for i in range(3,6): np.add.at(w,T[:,i],ar/3)
    return w
if FP:
    fcs=np.vstack([qs[:,c] for c in([0,1,2,4,5,6],[0,3,1,7,8,4],[1,3,2,8,9,5],[2,3,0,9,7,6])]); Y=xs[fcs[:,:3]]; T=fcs[(np.abs(np.hypot(Y[...,0],Y[...,1])-Ri)<2e-3).all(1)]; Y=xs[T[:,:3]]; ar=np.linalg.norm(np.cross(Y[:,1]-Y[:,0],Y[:,2]-Y[:,0]),axis=1)/2; wF=np.zeros(len(xs))
    for i in range(3,6): np.add.at(wF,T[:,i],ar/3)
    p,q_=FP; z_=xs[p,2]; tf=np.where(z_>50.19,a.ts,a.tr); kt_=a.gf/tf*wF[p]; kn_=3*kt_; e1=np.c_[xs[p,0],xs[p,1],0*z_]/Ri; e2=np.c_[-e1[:,1],e1[:,0],0*z_]; e3=np.tile([0,0,1.],(len(p),1)); KF=sp.csr_matrix((nd,nd)); 
    for e,k_ in((e1,kn_),(e2,kt_),(e3,kt_)):
        B_=sp.csr_matrix((np.r_[e.ravel(),-e.ravel()],(np.tile(np.repeat(np.arange(len(p)),3),2),np.r_[(3*p[:,None]+np.arange(3)).ravel(),(3*q_[:,None]+np.arange(3)).ravel()])),shape=(len(p),nd)); KF=KF+B_.T@sp.diags(k_)@B_
    K=K+KF
# load: normal force on the flank of the loaded tooth at rload, lines over the face width
side=a.dir   # force pushes tooth in +dir tangential
fl=np.where((np.abs(r-rload)<.22*m)&(xs[:,2]>zl[0]-1e-6)&(xs[:,2]<zl[1]+1e-6))[0]; 
half_t=lambda rr:pi/z-np.array([psi(max(t,rb)) for t in rr]); fl=fl[np.abs(np.abs(an[fl]-phi)-half_t(r[fl]))*r[fl]<.02]; fl=fl[(an[fl]-phi)*side<0]; wl=area(lambda P:(np.abs(np.abs(np.arctan2(P[...,1],P[...,0])-phi)-np.vectorize(lambda t:pi/z-psi(max(t,rb)))(np.hypot(P[...,0],P[...,1])))*rt<.03)&(np.hypot(P[...,0],P[...,1])<rf-.3*m)&((np.arctan2(P[...,1],P[...,0])-phi)*side<0))
w=np.zeros(len(xs)); w[fl]=wl[fl]; assert w.sum()>0; zz=(xs[:,2]-(zl[0]+zl[1])/2)/((zl[1]-zl[0])/2)
if a.khb>1: w*=np.maximum(0,1+min(a.khb-1,1)*zz) 
Fv=np.zeros((len(xs),3)); ac=phi-side*(pi/z-psi(rload)); ar=acos(rb/rload); dirv=np.array([-sin(ac)*side*cos(ar)+cos(ac)*sin(ar),cos(ac)*side*cos(ar)+sin(ac)*sin(ar),0]); Fv+=w[:,None]/w.sum()*Fn*dirv; print('normal load %.0f N at mean r %.3f; tangential moment %.2f N·m'%(Fn,(w*r).sum()/w.sum(),(xs[:,0]*Fv[:,1]-xs[:,1]*Fv[:,0]).sum()/1e3))
# --- supports as springs: (node, direction, k*area, gap, unilateral)
N=[];D=[];KK=[];GG=[];UU=[]
def add(w,nv,k,gap,uni):
    i=np.where(w>0)[0]; N.extend(i);D.extend(nv[i]);KK.extend(k*w[i]);GG.extend(np.broadcast_to(gap,len(i)));UU.extend([uni]*len(i))
er=np.c_[xs[:,0]/r,xs[:,1]/r,0*r]; et=np.c_[-er[:,1],er[:,0],0*r]; ez=np.tile([0,0,1.],(len(xs),1))
if a.ring==2:
    land=area(lambda P:(np.abs(np.hypot(P[...,0],P[...,1])-Ri)<2e-3)&((P[...,2]>50.19)|(not a.keys)))
    if a.hous:
        w_=area(lambda P:np.abs(P[...,2]-60)<1e-6); [add(w_,v,1e6,0,False) for v in(er,et,ez)]
    elif a.sup=='bond':
        add(land,er,a.kr,0,False);add(land,et,2e4,0,False);add(land,ez,2e4,0,False)
        if a.keys: rear=area(lambda P:(np.abs(np.hypot(P[...,0],P[...,1])-Ri)<2e-3)&(P[...,2]<50.21)); add(rear,er,8e3,0,False);add(rear,et,4e3,0,False)
    else:
        add(land,er,2e4,a.rplay,True); s0=np.zeros(len(xs)); s0[np.where((land>0))[0]]=1e-6; add(s0,ez,1.,0,False)
        for i,c in enumerate((0,pi/4)[:a.nk]):
            cx,cy=34.1*cos(c),34.1*sin(c); q=np.hypot(xs[:,0]-cx,xs[:,1]-cy); wk=area(lambda P:(np.abs(np.hypot(P[...,0]-cx,P[...,1]-cy)-1.95)<4e-3)&(np.hypot(P[...,0],P[...,1])>34.7)); nn=np.c_[(xs[:,0]-cx)/np.maximum(q,1e-9),(xs[:,1]-cy)/np.maximum(q,1e-9),0*q]; add(wk,nn,2e4,a.play,True)
else:
    fr=area(lambda P:np.abs(P[...,2]-37)<1e-6); fr[r<20.8]=0; [add(fr,v,1e6,0,False) for v in(er,et,ez)]
N,D,KK,GG,UU=np.array(N),np.array(D),np.array(KK),np.array(GG,float),np.array(UU); G=sp.csr_matrix((D.ravel(),(np.repeat(np.arange(len(N)),3),(3*N[:,None]+np.arange(3)).ravel())),shape=(len(N),nd))
from scipy.spatial import cKDTree
lo=np.where(np.abs(an-th0)*r<3e-4)[0]; hi=np.where(np.abs(an-th1)*r<3e-4)[0]; new_=(lambda i:(i>=n0)*50. if FP else 0*i); dd,ii=cKDTree(np.c_[xs[hi],new_(hi)]).query(np.c_[-xs[lo,1],xs[lo,0],xs[lo,2],new_(lo)]); assert dd.max()<1e-3 and len(lo)==len(hi); dep={}
for l,h in zip(lo,hi[ii]): dep[3*h]=(3*l+1,-1.);dep[3*h+1]=(3*l,1.);dep[3*h+2]=(3*l+2,1.)
fr_=[d for d in range(nd) if d not in dep]; col=dict(zip(fr_,range(len(fr_)))); Tm=sp.csr_matrix(([1.]*len(fr_)+[c for _,c in dep.values()],(fr_+list(dep),list(range(len(fr_)))+[col[i] for i,_ in dep.values()])),shape=(nd,len(fr_)))
K0=(Tm.T@K@Tm).tocsr(); GT=(G@Tm).tocsr(); act=np.ones(len(N),bool); solve=pfe.Solver(); f0=Tm.T@Fv.ravel()
if a.sup=='keys': act=(~UU)|((GG<=a.play)&(np.einsum('ij,ij->i',D,et[N])*side>.3))|((GG==a.rplay)&(r[N]>34.55))
eps=sp.eye(K0.shape[0],format='csr')*1e-3; t0=time.time()
for it in range(40):
    i=np.where(act)[0]; Ga=GT[i]; v=solve((K0+eps+Ga.T@sp.diags(KK[i])@Ga).tocsr(),f0+Ga.T@(KK[i]*GG[i]*UU[i])); un_=GT@v; new=(~UU)|(un_>GG); ch=(new!=act).sum(); act=new
    if ch==0: break
u=(Tm@v).reshape(-1,3); fc_=np.where(act,KK*(un_-GG*UU),0); print('contact iterations %d (%.0fs); support torque %.2f N·m; max rigid turn %.3f mm'%(it+1,time.time()-t0,-(fc_*np.einsum('ij,ij->i',D,et[N])*r[N]).sum()/1e3,np.einsum('ij,ij->i',u,et).max()))
Sg,_=pfe.nodal_stress(xs,qs,u,206000.,.3); row=np.c_[np.arange(len(xs)),Sg]; vm=mises(row); pr=principal(row)
def mx(k,lab):
    i=np.where(k)[0]; j=i[np.argmax(pr[i,2])]; k2=i[np.argmax(vm[i])]; print('  %-30s p1 %.0f MPa @ r%.2f, %.2f deg, z%.1f | mises %.0f'%(lab,pr[j,2],r[j],degrees(an[j]),xs[j,2],vm[k2])); return pr[j,2]
if FP:
    du=u[p]-u[q_]; tq=(du*e2).sum(1)*a.gf/tf; tz=(du*e3).sum(1)*a.gf/tf; tn=(du*e1).sum(1)*3*a.gf/tf; W_=wF[p]; k=W_>0; tv=np.hypot(tq,tz)
    for lab,m_ in(('land s50.2-56',z_>50.19),('rear band',z_<50.21)): m_=m_&k; print('  film %-14s carries %.0f %% of the torque; mean shear %.2f, 99%% %.1f, largest pull-off %.1f MPa'%(lab,100*abs((tq*W_)[m_].sum()*Ri/1e3)/abs((xs[:,0]*Fv[:,1]-xs[:,1]*Fv[:,0]).sum()/1e3),abs((tq*W_)[m_].sum())/W_[m_].sum(),np.percentile(tv[m_],99),np.percentile(tn[m_],99.5)))
near=np.abs(an-phi)<1.6*2*pi/z; T_=(an-phi)*side
root=mx(near&(r>rf-.6*m)&(r<rf+.02),'tooth root'); mx(near&(r>rf-.6*m)&(r<rf+.02)&(xs[:,2]>zl[0]+1.5)&(xs[:,2]<zl[1]-1.5),'  root, inner part of the face')
if a.ring==2 and a.keys: mx((r>34.52)&(xs[:,2]<50.3)&(r<35.2)&(np.minimum(abs(an),abs(an-pi/4))*34.5<2.6),'key root')
if a.ring==1: mx((np.abs(r-20.8)<.25)&(xs[:,2]>34.),'flange corner'); mx((r>20.6)&(xs[:,2]<34.4),'rim outside')
if a.sup=='keys':
    for i,c in enumerate((0,pi/4)[:a.nk]):
        k=act&(np.abs(np.arctan2(xs[N,1],xs[N,0])-c)*34.5<2.5)&(GG==a.play)&UU; F3=(fc_[k,None]*D[k]).sum(0); print('  key %d carries %.0f N tangential, %.0f N radial; peak pressure %.0f MPa'%(i,-F3@np.array([-sin(c),cos(c),0]) if 0 else abs(F3@np.array([-sin(c),cos(c),0])),F3@np.array([cos(c),sin(c),0]),(un_[k]-GG[k]).max()*2e4 if k.any() else 0))
