"""2D plane-stress FE of a thin ring gear: 4 planet contacts, outer bore by one-sided springs, pins in half grooves. Root stress = max principal in the fillet."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import gmsh, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from math import *
E,nu=206000.,.3; AL=radians(20); inv=lambda a:tan(a)-a
INDEX=False
def GA(ng,z):
    a=[2*pi*k/ng for k in range(ng)]
    return [(round(x/(2*pi/z)-.5)+.5)*2*pi/z for x in a] if INDEX else a
def ringmesh(m,z,x,rt,rf,OD,ng,gc,phase,h=.05,rho=.25,ext=False,bore=None,bl=0.):
    """internal gear (or external if ext). tooth k centre for internal at (k+.5) pitch; spaces at k"""
    g=gmsh; g.initialize(); g.option.setNumber('General.Terminal',0); g.model.add('r'); o=g.model.occ
    rp=m*z/2; rb=rp*cos(AL); half=(pi/4+x*tan(AL))*m/rp+bl/2/rp; psi=lambda r: half+inv(AL)-inv(acos(min(1,rb/r)))
    pts=[]; rl=np.linspace(rt,rf,9); arr=[]
    # space outline as spline flanks; root circle arc; fillet by occ later -> build with explicit fillet circle by offset polygon
    import shapely.geometry as sg, shapely.ops as so
    def space(k,n=60):
        R=np.linspace(rt-.4*m,rf,n); L=[(r*cos(k*2*pi/z+psi(max(r,rb))),r*sin(k*2*pi/z+psi(max(r,rb)))) for r in R]; A=np.linspace(psi(rf),-psi(rf),14)[1:-1]; top=[(rf*cos(k*2*pi/z+a),rf*sin(k*2*pi/z+a)) for a in A]; Q=[(r*cos(k*2*pi/z-psi(max(r,rb))),r*sin(k*2*pi/z-psi(max(r,rb)))) for r in R[::-1]]
        P=sg.Polygon(L+top+Q); return P.buffer(-rho,quad_segs=10).buffer(rho,quad_segs=10)
    c=lambda r: sg.Point(0,0).buffer(r,quad_segs=256)
    ring=c(OD/2).difference(c(rt)).difference(so.unary_union([space(k) for k in range(z)]))
    if ng: ring=ring.difference(so.unary_union([sg.Point(gc/2*cos(a_),gc/2*sin(a_)).buffer(1.5,quad_segs=16) for a_ in GA(ng,z)]))
    ring=ring.simplify(.002); 
    if ring.geom_type!='Polygon': ring=max(ring.geoms,key=lambda q:q.area)
    def loop(co):
        co=np.array(co)[:-1]; keep=[0]
        for i in range(1,len(co)):
            if np.linalg.norm(co[i]-co[keep[-1]])>.012: keep.append(i)
        co=co[keep]; p=[o.addPoint(a,b,0) for a,b in co]; return o.addCurveLoop([o.addLine(p[i],p[(i+1)%len(p)]) for i in range(len(p))])
    o.addPlaneSurface([loop(ring.exterior.coords)]+[loop(q.coords) for q in ring.interiors]); o.synchronize()
    f=g.model.mesh.field; ids=[]
    for q in range(4):
        a=phase+q*pi/2; i=f.add('MathEval'); f.setString(i,'F',f'{h}+.45*Min(1,Max(0,(Sqrt((x-({rf*cos(a)}))^2+(y-({rf*sin(a)}))^2)-2.6)/4))'); ids.append(i)
    i=f.add('Min'); f.setNumbers(i,'FieldsList',ids); f.setAsBackgroundMesh(i)
    for k,v in(('Mesh.MeshSizeExtendFromBoundary',0),('Mesh.MeshSizeFromPoints',0),('Mesh.ElementOrder',2),('Mesh.MeshSizeMax',.5)): g.option.setNumber(k,v)
    g.model.mesh.generate(2); t,cc,_=g.model.mesh.getNodes(); X=np.zeros((int(t.max())+1,2)); X[t.astype(int)]=cc.reshape(-1,3)[:,:2]
    et,_,en=g.model.mesh.getElements(2); T=en[list(et).index(9)].reshape(-1,6).astype(int); be,_,bn=g.model.mesh.getElements(1); L=bn[list(be).index(8)].reshape(-1,3).astype(int); g.finalize()
    u,iv=np.unique(T,return_inverse=True); return X[u],iv.reshape(-1,6),np.searchsorted(u,L),psi,rb
class FE:
    def __init__(s,X,T,L,b):
        s.X,s.T,s.L,s.b=X,T,L,b; n=len(X); p=X[T[:,:3]]; d1=p[:,1]-p[:,0]; d2=p[:,2]-p[:,0]; neg=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]<0; T[neg]=T[neg][:,[0,2,1,5,4,3]]
        s.C=E/(1-nu*nu)*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]]); XE=X[T]; Ke=0
        for r,q in((1/6,1/6),(2/3,1/6),(1/6,2/3)): B,d=s.B(r,q,XE); Ke=Ke+np.einsum('eki,kl,elj,e->eij',B,s.C,B,d/6*b)
        s.dof=np.stack([2*T,2*T+1],2).reshape(-1,12); s.K=sp.csc_matrix((Ke.ravel(),(np.repeat(s.dof,12,1).ravel(),np.tile(s.dof,(1,12)).ravel())),shape=(2*n,2*n))
        s.w=np.zeros(n); l=np.linalg.norm(X[L[:,1]]-X[L[:,0]],axis=1); [np.add.at(s.w,L[:,i],l*c) for i,c in((0,1/6),(1,1/6),(2,2/3))]; s.bn=np.unique(L); s.n=n
    def B(s,r,q,XE):
        c=1-r-q; dr=np.array([-(4*c-1),4*r-1,0,4*(c-r),4*q,-4*q]); ds=np.array([-(4*c-1),0,4*q-1,-4*r,4*r,4*(c-q)])
        J=np.stack([np.einsum('i,eij->ej',dr,XE),np.einsum('i,eij->ej',ds,XE)],1); d=np.linalg.det(J); g=np.linalg.solve(J,np.broadcast_to(np.stack([dr,ds]),(len(XE),2,6))); B=np.zeros((len(XE),3,12)); B[:,0,0::2]=g[:,0]; B[:,1,1::2]=g[:,1]; B[:,2,0::2]=g[:,1]; B[:,2,1::2]=g[:,0]; return B,d
    def solve(s,f,con,fix=None):
        ni=np.array([c[0] for c in con],int); nv=np.array([c[1] for c in con]); gp=np.array([c[2] for c in con]); kc=np.array([c[3] for c in con])*s.b; act=np.ones(len(con),bool) if fix is None else np.ones(len(con),bool)
        for it in range(60):
            a=np.where(act)[0]; G=sp.csc_matrix((nv[a].ravel(),(np.repeat(np.arange(len(a)),2),np.stack([2*ni[a],2*ni[a]+1],1).ravel())),shape=(len(a),2*s.n))
            U=sl.splu((s.K+G.T@sp.diags(kc[a])@G+sp.eye(2*s.n)*1e-2).tocsc(),permc_spec='MMD_AT_PLUS_A',options=dict(SymmetricMode=True),diag_pivot_thresh=.01).solve(f+G.T@(kc[a]*gp[a])); un=(U.reshape(-1,2)[ni]*nv).sum(1); new=un>gp
            if (new==act).all(): break
            act=new
        s.U=U; S=np.zeros((s.n,3)); ct=np.zeros(s.n); XE=s.X[s.T]
        for j,(r,q) in enumerate(((0,0),(1,0),(0,1),(.5,0),(.5,.5),(0,.5))): B,_=s.B(r,q,XE); np.add.at(S,s.T[:,j],np.einsum('kl,elj,ej->ek',s.C,B,U[s.dof])); np.add.at(ct,s.T[:,j],1)
        S/=ct[:,None]; m_=(S[:,0]+S[:,1])/2; r=np.sqrt(((S[:,0]-S[:,1])/2)**2+S[:,2]**2); return m_+r,m_-r
