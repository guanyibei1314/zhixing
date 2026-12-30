"""2D plane-strain model of ring gear 2 with 8 dowels in half-grooves and an aluminium bore around it.
All contacts by compression-only penalty springs iterated in python (own solver, scipy) - independent of ccx."""
import gmsh, numpy as np, sys, scipy.sparse as sp, scipy.sparse.linalg as sl, cadquery as cq
hf=float(sys.argv[1]); gap=float(sys.argv[2]); phase=float(sys.argv[3]); pgap=float(sys.argv[4]) if len(sys.argv)>4 else 0.; K=float(sys.argv[5]) if len(sys.argv)>5 else 1.
cr2=lambda a,b: a[...,0]*b[...,1]-a[...,1]*b[...,0]
E,nu,b=206000.,.3,12.
s=cq.importers.importStep('/home/claude/agent-EdjGla/design/exports/ring2.step'); f=s.faces('<Z'); cq.exporters.export(cq.Workplane(obj=f.val()),'fe/ring2face.step')
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.model.add('r'); gmsh.model.occ.importShapes('fe/ring2face.step'); gmsh.model.occ.synchronize()
F=gmsh.model.mesh.field; ids=[]
for k in range(8):
    a=np.radians(45*k); i=F.add('MathEval'); F.setString(i,'F',f'{hf}+(.6-{hf})*Min(1,Max(0,sqrt((x-({33.05*np.cos(a)}))^2+(y-({33.05*np.sin(a)}))^2)-.8)/2.5)'); ids.append(i)
i=F.add('Min'); F.setNumbers(i,'FieldsList',ids); F.setAsBackgroundMesh(i)
for q,v in (('Mesh.MeshSizeExtendFromBoundary',0),('Mesh.MeshSizeFromPoints',0),('Mesh.MeshSizeFromCurvature',0),('Mesh.ElementOrder',2),('Mesh.MeshSizeMax',.6)): gmsh.option.setNumber(q,v)
gmsh.model.mesh.generate(2); t,c,_=gmsh.model.mesh.getNodes(); X=np.zeros((int(t.max())+1,2)); X[t.astype(int)]=c.reshape(-1,3)[:,:2]
et,_,en=gmsh.model.mesh.getElements(2); T=en[list(et).index(9)].reshape(-1,6).astype(int)
bet,_,ben=gmsh.model.mesh.getElements(1); L=ben[list(bet).index(8)].reshape(-1,3).astype(int); gmsh.finalize()
u,inv=np.unique(T,return_inverse=True); T=inv.reshape(-1,6); L=np.searchsorted(u,L); X=X[u]; n=len(X)
p=X[T[:,:3]]; ar=cr2(p[:,1]-p[:,0],p[:,2]-p[:,0]); fl=ar<0; T[fl]=T[fl][:,[0,2,1,5,4,3]]
C=E/((1+nu)*(1-2*nu))*np.array([[1-nu,nu,0],[nu,1-nu,0],[0,0,(1-2*nu)/2]])
def Bm(r,s,XE):
    c=1-r-s; dr=np.array([-(4*c-1),4*r-1,0,4*(c-r),4*s,-4*s]); ds=np.array([-(4*c-1),0,4*s-1,-4*r,4*r,4*(c-s)])
    J=np.stack([np.einsum('i,eij->ej',dr,XE),np.einsum('i,eij->ej',ds,XE)],1); d=np.linalg.det(J); g=np.linalg.solve(J,np.broadcast_to(np.stack([dr,ds]),(len(XE),2,6)))
    B=np.zeros((len(XE),3,12)); B[:,0,0::2]=g[:,0]; B[:,1,1::2]=g[:,1]; B[:,2,0::2]=g[:,1]; B[:,2,1::2]=g[:,0]; return B,d
XE=X[T]; Ke=0
for r,s_ in ((1/6,1/6),(2/3,1/6),(1/6,2/3)):
    B,d=Bm(r,s_,XE); assert d.min()>0; Ke=Ke+np.einsum('eki,kl,elj,e->eij',B,C,B,d/6*b)
dof=np.stack([2*T,2*T+1],2).reshape(-1,12); KK=sp.csc_matrix((Ke.ravel(),(np.repeat(dof,12,1).ravel(),np.tile(dof,(1,12)).ravel())),shape=(2*n,2*n))
rad=np.hypot(*X.T); bn=np.unique(L); 
# boundary node tributary lengths on outer circle and in grooves
w=np.zeros(n); ln=np.linalg.norm(X[L[:,1]]-X[L[:,0]],axis=1); np.add.at(w,L[:,0],ln/6); np.add.at(w,L[:,1],ln/6); np.add.at(w,L[:,2],2*ln/3)
con=[]; cs=[]
out=bn[rad[bn]>34.59]; 
for i in out: con.append((i,X[i]/rad[i],gap,2e5*w[i]))         # bore blocks outward motion
gk=[]
for k in range(8):
    c=34.6*np.array([np.cos(np.pi/4*k),np.sin(np.pi/4*k)]); d=X-c; r=np.hypot(*d.T); g=bn[(abs(r[bn]-1.5)<.004)]; gk.append(len(con))
    for i in g: con.append((i,-d[i]/r[i],pgap,2e5*w[i]))   # pin (fixed) blocks motion of the groove wall toward the pin axis
gk.append(len(con)); ni=np.array([c[0] for c in con]); nv=np.array([c[1] for c in con]); gp=np.array([c[2] for c in con]); kc=np.array([c[3] for c in con])*b
# planet tooth loads: at phase, 4 planets 90deg apart: normal force on the flank nearest, at r~32.0 (mid height)
aw=np.radians(22.30); Fn=897/np.cos(aw)*K; f=np.zeros(2*n); fl=[]
rin=np.hypot(*X[bn].T)
for q in range(4):
    a0=np.radians(phase+90*q); a=np.arctan2(X[bn,1],X[bn,0]); da=(a-a0+np.pi)%(2*np.pi)-np.pi
    m=(da>0)&(da<np.radians(3.2))&(abs(rin-32.0)<.12); j=bn[m][np.argmin(da[m])]; tt=np.array([-np.sin(a0),np.cos(a0)]); rr=np.array([np.cos(a0),np.sin(a0)])
    near=bn[(np.linalg.norm(X[bn]-X[j],axis=1)<.12)&(rin<32.7)]; v=Fn*(np.cos(aw)*tt+np.sin(aw)*rr); f[2*near]+=v[0]/len(near); f[2*near+1]+=v[1]/len(near); fl.append(X[j])
act=np.ones(len(con),bool)
for it in range(60):
    a=np.where(act)[0]; r_=np.repeat(np.arange(len(a)),2); G=sp.csc_matrix((nv[a].ravel(),(r_,np.stack([2*ni[a],2*ni[a]+1],1).ravel())),shape=(len(a),2*n))
    U=sl.spsolve((KK+G.T@sp.diags(kc[a])@G+sp.eye(2*n)*1e-3).tocsc(),f+G.T@(kc[a]*gp[a])); un=(U.reshape(-1,2)[ni]*nv).sum(1); new=un>gp
    if (new==act).all(): break
    act=new
fc=np.where(act,kc*(un-gp),0); R=-(fc[:,None]*nv).sum(0); fa=f.reshape(-1,2); Tq=cr2(X,fa).sum()/1e3; Tr=cr2(X[ni],-fc[:,None]*nv).sum()/1e3
print(f'hf={hf} OD gap={gap*1e3:.0f}um pin gap={pgap*1e3:.0f}um phase={phase} K={K}: {n} nodes, it {it}; applied F {fa.sum(0).round(1)} T {Tq:.1f} Nm; reactions {R.round(1)} T {Tr:.1f}')
print('  dowel forces N:',[round(float(np.linalg.norm((fc[gk[k]:gk[k+1],None]*nv[gk[k]:gk[k+1]]).sum(0)))) for k in range(8)],' bore force sum %.0f N'%fc[:gk[0]].sum())
S=np.zeros((n,3)); cnt=np.zeros(n)
for j,(r,s_) in enumerate(((0,0),(1,0),(0,1),(.5,0),(.5,.5),(0,.5))):
    B,d=Bm(r,s_,XE); sg=np.einsum('kl,elj,ej->ek',C,B,U[dof]); np.add.at(S,T[:,j],sg); np.add.at(cnt,T[:,j],1)
S/=cnt[:,None]; sz=nu*(S[:,0]+S[:,1]); vm=np.sqrt(.5*((S[:,0]-S[:,1])**2+(S[:,1]-sz)**2+(sz-S[:,0])**2)+3*S[:,2]**2); p1=(S[:,0]+S[:,1])/2+np.sqrt(((S[:,0]-S[:,1])/2)**2+S[:,2]**2)
for k in range(8):
    a=np.pi/4*k; m=(np.linalg.norm(X-33.0*np.array([np.cos(a),np.sin(a)]),axis=1)<.75); i=np.where(m)[0]; j=i[p1[i].argmax()]; print('  web at %3d deg: max p1 %.0f MPa, vM %.0f at r=%.2f ang=%.2f'%(45*k,p1[j],vm[i].max(),rad[j],np.degrees(np.arctan2(X[j,1],X[j,0]))))
ang=np.degrees(np.arctan2(X[:,1],X[:,0])); m=(abs((ang+22.5)%45-22.5)>5)&(rad>32.6); j=np.where(m)[0][p1[m].argmax()]; print('  rim/roots away from dowels: max p1 %.0f at %.1f deg r %.2f; max radial growth %.1f um'%(p1[j],ang[j],rad[j],1e3*(U.reshape(-1,2)*X).sum(1).max()/34.))
from scipy.interpolate import LinearNDInterpolator
near=np.hypot(X[:,0]-33,X[:,1])<2; 
for k,da in ((0,0.),(2,.75),(4,1.9),(6,-.75)):
    a=np.pi/4*k+np.radians(da); d=np.array([np.cos(a),np.sin(a)]); t=np.array([-d[1],d[0]]); m=np.linalg.norm(X-33.1*d,axis=1)<1.6; I=LinearNDInterpolator(X[m],S[m]); r=np.linspace(32.9,33.75,1701); s=I(r[:,None]*d); g=np.hypot(*(r[:,None]*d-34.6*np.array([np.cos(np.pi/4*k),np.sin(np.pi/4*k)])).T); ok=(g>1.5)&(r>32.9145)&~np.isnan(s[:,0]); r=r[ok]; s=s[ok]
    st=s[:,0]*t[0]**2+s[:,1]*t[1]**2+2*s[:,2]*t[0]*t[1]; h=r[-1]-r[0]; mem=np.trapezoid(st,r)/h; ben=6*np.trapezoid(st*(r-r.mean()),r)/h**2; print('  section through web %3d deg: thickness %.3f, hoop membrane %.0f, bending +/-%.0f -> linearised max %.0f MPa'%(45*k,h,mem,abs(ben),abs(mem)+abs(ben) if mem>0 else mem+abs(ben)))
V=np.array([(-(-fc[gk[k]:gk[k+1],None]*nv[gk[k]:gk[k+1]])).sum(0) for k in range(8)])  # force of ring on pin
rt=[(V[k]@np.array([np.cos(np.pi/4*k),np.sin(np.pi/4*k)]),V[k]@np.array([-np.sin(np.pi/4*k),np.cos(np.pi/4*k)])) for k in range(8)]
print('  force on pins (radial,tangential):',[(round(a),round(b_)) for a,b_ in rt]); np.save('fe/pinforce_%g_%g_%g.npy'%(gap,phase,K),np.array(rt))
