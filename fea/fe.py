"""gmsh (C3D10) -> CalculiX helpers, independent of the page's solver."""
import gmsh,numpy as np,subprocess,os,re,time
def rot(v,a): c,s=np.cos(a),np.sin(a); return np.array([c*v[...,0]-s*v[...,1],s*v[...,0]+c*v[...,1],v[...,2]]).T
class Mesh:
    """load solids (cadquery), fragment inside each group, mesh; keep per-solid elements and per-surface tri6"""
    def __init__(s,groups,sizer,hmin,hmax,cyc=None,grow=None,opt=True,verbose=0):
        g=gmsh; g.initialize(); g.option.setNumber('General.Verbosity',verbose); g.model.add('m'); s.vol={}
        import cadquery as cq
        for name,shapes in groups:           # shapes in one group share nodes at their interfaces
            tags=[]
            for i,sh in enumerate(shapes):
                f='/tmp/_g%d_%s_%d.brep'%(os.getpid(),name,i); sh.exportBrep(f); tags.append([t for t in g.model.occ.importShapes(f) if t[0]==3])
            if len(shapes)>1:
                _,mp=g.model.occ.fragment(tags[0],sum(tags[1:],[])); k=0
                for i,tt in enumerate(tags):
                    s.vol[name+str(i)]=[]
                    for _ in tt: s.vol[name+str(i)]+=[v for d,v in mp[k] if d==3]; k+=1
            else: s.vol[name]=[v for d,v in tags[0]]
        g.model.occ.synchronize()
        if cyc:                               # cyc=(angle, test(low side centroid)): periodic faces about z
            ang,isLow=cyc; c,sn=np.cos(ang),np.sin(ang); low=[];high=[]
            for d,t in g.model.getEntities(2):
                com=np.array(g.model.occ.getCenterOfMass(2,t)); k=isLow(com,t)
                if k==-1: low.append((t,com))
                elif k==1: high.append((t,com))
            for t,com in low:
                r=rot(com,ang); m=min(high,key=lambda q:np.linalg.norm(q[1]-r)); assert np.linalg.norm(m[1]-r)<1e-3,(com,r,m)
                g.model.mesh.setPeriodic(2,[m[0]],[t],[c,-sn,0,0,sn,c,0,0,0,0,1,0,0,0,0,1])
            s.ncyc=(len(low),len(high))
        g.model.mesh.setSizeCallback(lambda dim,tag,x,y,z,lc:float(np.clip(sizer(x,y,z),hmin,hmax)))
        for k,v in(('Mesh.MeshSizeExtendFromBoundary',0),('Mesh.MeshSizeFromPoints',0),('Mesh.MeshSizeFromCurvature',0),('Mesh.Algorithm',6),('Mesh.Algorithm3D',10 if opt=='hxt' else 1),('Mesh.ElementOrder',2),('Mesh.SecondOrderLinear',0),('Mesh.HighOrderOptimize',0),('Mesh.Optimize',1)): g.option.setNumber(k,v)
        t0=time.time(); g.model.mesh.generate(3)
        nt,xy,_=g.model.mesh.getNodes(); order=np.argsort(nt); s.nid=nt[order].astype(int); s.x=xy.reshape(-1,3)[order]; s.ix=np.zeros(s.nid.max()+1,int); s.ix[s.nid]=np.arange(len(s.nid))
        s.el={}; s.eid0={}; e0=1; s.tets=[]
        for n,vs in s.vol.items():
            L=[]
            for v in vs:
                ty,_,nd=g.model.mesh.getElements(3,v)
                for a,b in zip(ty,nd):
                    if a==11: L.append(b.reshape(-1,10).astype(int))
            q=np.vstack(L)[:,[0,1,2,3,4,5,6,7,9,8]]; q=s.fix(q); s.el[n]=q; s.eid0[n]=e0; e0+=len(q)
        s.repair()
        s.sf={}
        for d,t in g.model.getEntities(2):
            ty,_,nd=g.model.mesh.getElements(2,t); up,_=g.model.getAdjacencies(2,t)
            for a,b in zip(ty,nd):
                if a==9: s.sf[t]=dict(tri=b.reshape(-1,6).astype(int),vol=[n for n,vs in s.vol.items() if set(vs)&set(up.tolist())])
        for t in s.sf: s.sf[t]['c']=np.array(g.model.occ.getCenterOfMass(2,t)); s.sf[t]['bb']=np.array(g.model.getBoundingBox(2,t)); s.sf[t]['type']=g.model.getType(2,t)
        g.finalize(); s.time=time.time()-t0
        s.fmap={}
        for n,q in s.el.items():
            for k,(i,j,l) in enumerate(((0,1,2),(0,3,1),(1,3,2),(2,3,0)),1):
                key=np.sort(q[:,[i,j,l]],1)
                for r,kk in enumerate(map(tuple,key)): s.fmap.setdefault(kk,[]).append((n,s.eid0[n]+r,k))
    def fix(s,q):
        p=s.x[s.ix[q[:,:4]]]; v=np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),p[:,3]-p[:,0]); assert (v>0).all() or (v<0).all() ; 
        if v[0]<0: q=q[:,[0,2,1,3,6,5,4,7,9,8]]
        return q
    def jac(s,q):
        L=[(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)]+[tuple(.58541 if i==j else .13820 for j in range(4)) for i in range(4)]
        X=s.x[s.ix[q]]; best=np.full(len(q),1e9); dl=np.array([[-1,-1,-1],[1,0,0],[0,1,0],[0,0,1.]]); ed=[(0,1),(1,2),(0,2),(0,3),(1,3),(2,3)]
        for l in L:
            dN=np.vstack([(4*l[i]-1)*dl[i] for i in range(4)]+[4*(l[a]*dl[b]+l[b]*dl[a]) for a,b in ed]); J=np.einsum('ik,tij->tjk',dN,X); best=np.minimum(best,np.linalg.det(J))
        return best
    def repair(s):
        s.nfix=0; ed=[(0,1),(1,2),(0,2),(0,3),(1,3),(2,3)]
        for it in range(5):
            bad=0
            for n,q in s.el.items():
                p=s.x[s.ix[q[:,:4]]]; v=np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),p[:,3]-p[:,0]); k=np.where(s.jac(q)<.08*v)[0]; bad+=len(k)
                for e in k:
                    for j,(a,b) in enumerate(ed): s.x[s.ix[q[e,4+j]]]=(s.x[s.ix[q[e,a]]]+s.x[s.ix[q[e,b]]])/2
            s.nfix+=bad
            if not bad: break
    def surf(s,test,vol=None): return [t for t,f in s.sf.items() if (vol is None or vol in f['vol']) and test(f)]
    def tris(s,ts): return np.vstack([s.sf[t]['tri'] for t in ts])
    def faces(s,ts,vol): return [next((e,k) for n,e,k in s.fmap[tuple(sorted(r[:3]))] if n==vol) for r in s.tris(ts)]
    def nodes(s,ts): return np.unique(s.tris(ts))
    def P(s,n): return s.x[s.ix[n]]
    def load(s,ts,trac,total=None,vol=None):
        """consistent nodal forces of traction trac(x,normal)->(n,3); scaled so the resultant along total is |total|"""
        T=s.tris(ts); X=s.P(T); F=np.zeros((len(s.x),3)); a=1/6.;b=2/3.
        for (u,v) in((a,a),(b,a),(a,b)):
            w=1-u-v; N=np.array([w*(2*w-1),u*(2*u-1),v*(2*v-1),4*w*u,4*u*v,4*v*w]); Nu=np.array([1-4*w,4*u-1,0,4*(w-u),4*v,-4*v]); Nv=np.array([1-4*w,0,4*v-1,-4*u,4*u,4*(w-v)])
            x=np.einsum('i,tij->tj',N,X); n=np.cross(np.einsum('i,tij->tj',Nu,X),np.einsum('i,tij->tj',Nv,X)); A=np.linalg.norm(n,axis=1); q=trac(x,n/A[:,None])
            for i in range(6): np.add.at(F,s.ix[T[:,i]],(N[i]*A/6)[:,None]*q)
        if total is not None:
            total=np.array(total,float); R=F.sum(0); F*=np.linalg.norm(total)/abs(R@total/np.linalg.norm(total))
        return F
def wr(f,ids,n=10):
    ids=[str(i) for i in ids]
    for i in range(0,len(ids),n): f.write(', '.join(ids[i:i+n])+',\n')
def base(f,m):
    f.write('*NODE, NSET=NALL\n'); np.savetxt(f,np.c_[m.nid,m.x],fmt='%d, %.9g, %.9g, %.9g')
    for n,q in m.el.items(): f.write('*ELEMENT, TYPE=C3D10, ELSET=E%s\n'%n); np.savetxt(f,np.c_[np.arange(len(q))+m.eid0[n],q],fmt='%d, '*10+'%d')
def surface(f,name,fc): 
    f.write('*SURFACE, NAME=%s, TYPE=ELEMENT\n'%name); f.writelines('%d, S%d\n'%e for e in fc)
def cload(f,m,F):
    for i in np.nonzero(np.abs(F).max(1)>1e-9)[0]:
        for k in range(3):
            if abs(F[i,k])>1e-9: f.write('%d, %d, %.8g\n'%(m.nid[i],k+1,F[i,k]))
def ccx(job,wd='run'):
    t0=time.time(); env=dict(os.environ,OMP_NUM_THREADS='2',CCX_NPROC_EQUATION_SOLVER='2'); r=subprocess.run(['flock','/tmp/fe.lock','ccx','-i',job],cwd=wd,env=env,capture_output=True,text=True); open(f'{wd}/{job}.log','w').write(r.stdout+r.stderr)
    ok='Job finished' in r.stdout and '*ERROR' not in r.stdout; print(job,'ok' if ok else 'FAILED','%.0f s'%(time.time()-t0),flush=True); 
    if not ok: print(r.stdout[-1200:])
    return ok
def frd(path):
    """returns list of steps: {time, DISP:{}, STRESS:{}...} as arrays aligned to node ids"""
    out=[];cur=None;blk=None;t=None
    for L in open(path):
        if L.startswith('  100C'): t=float(L[12:24])
        elif L.startswith(' -4'): 
            blk=L.split()[1]
            if not out or out[-1]['t']!=t: out.append({'t':t})
            cur=out[-1][blk]=[]
        elif L.startswith(' -1') and blk: cur.append((int(L[3:13]),)+tuple(float(L[13+12*i:25+12*i]) for i in range((len(L.rstrip('\n'))-13)//12)))
        elif L.startswith(' -3'): blk=None
    for o in out:
        for k in list(o):
            if k!='t': o[k]=np.array(o[k])
    return out
def mises(S): a=S[:,1:7]; return np.sqrt(.5*((a[:,0]-a[:,1])**2+(a[:,1]-a[:,2])**2+(a[:,2]-a[:,0])**2)+3*(a[:,3]**2+a[:,4]**2+a[:,5]**2))
def principal(S): a=S[:,1:7]; M=np.zeros((len(a),3,3)); M[:,0,0],M[:,1,1],M[:,2,2]=a[:,0],a[:,1],a[:,2]; M[:,0,1]=M[:,1,0]=a[:,3]; M[:,1,2]=M[:,2,1]=a[:,4]; M[:,0,2]=M[:,2,0]=a[:,5]; return np.linalg.eigvalsh(M)
def gci(h,f):
    """Celik et al.: h fine->coarse, f same order"""
    r21,r32=h[1]/h[0],h[2]/h[1]; e21,e32=f[1]-f[0],f[2]-f[1]
    if e21==0 or e32/e21<=0: return dict(p=None,ext=None,gci=3*max(abs(e21),abs(e32))/abs(f[0])*100,osc=True)
    s=np.sign(e32/e21);p=2.
    for _ in range(200): p=abs(np.log(abs(e32/e21))+np.log((r21**p-s)/(r32**p-s)))/np.log(r21)
    ext=(r21**p*f[0]-f[1])/(r21**p-1); return dict(p=p,ext=ext,gci=125*abs(e21/f[0])/(r21**p-1),osc=False)
def cylf(m,ax,R,z0=-1e9,z1=1e9,tol=2e-3):
    """surfaces whose nodes all lie on radius R about the axis ax, within z0..z1"""
    def t(f): 
        x=m.P(np.unique(f['tri'][:,:3])); return np.abs(np.hypot(x[:,0]-ax[0],x[:,1]-ax[1])-R).max()<tol and x[:,2].min()>z0-1e-4 and x[:,2].max()<z1+1e-4
    return t
def planef(m,z,extra=lambda c:True,tol=1e-4):
    def t(f): x=m.P(np.unique(f['tri'])); return np.abs(x[:,2]-z).max()<tol and extra(f['c'])
    return t
