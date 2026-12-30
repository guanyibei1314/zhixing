"""Own small FE driver: gmsh mesh -> CalculiX C3D10 -> frd reader. Units N, mm, MPa."""
import gmsh, numpy as np, subprocess, os, time
STEP='/home/claude/agent-EdjGla/design/exports/'
MAT={'al':(71700.,.33),'st':(206000.,.30),'pin':(210000.,.30)}
G=[(1/3,1/3,.225)]+[(a,b,w) for w,A,B in((.13239415278850616,.059715871789770,.470142064105115),(.12593918054482717,.797426985353087,.101286507323456)) for a,b in((A,B),(B,A),(B,B))]
class M:
    def __init__(s,name): s.name=name; gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',2); gmsh.model.add(name); s.vol={}; s.cload={}; s.bc=[]; s.extra=''; s.eq=[]
    def step(s,key,file,mat,move=None,rot=None):
        v=[x for x in gmsh.model.occ.importShapes(file if '/' in file else STEP+file+'.step') if x[0]==3]
        if rot: gmsh.model.occ.rotate(v,0,0,0,0,0,1,np.radians(rot))
        if move: gmsh.model.occ.translate(v,*move)
        s.vol[key]=[v,mat]; return v
    def glue(s):
        ks=list(s.vol); allv=sum((s.vol[k][0] for k in ks),[]); out,mp=gmsh.model.occ.fragment(allv,[]); i=0; used=set()
        for k in ks:
            n=len(s.vol[k][0]); t=[x for m in mp[i:i+n] for x in m if x not in used]; used|=set(t); s.vol[k][0]=t; i+=n
        gmsh.model.occ.synchronize()
    def mesh(s,h,fields=(),curv=14):
        """fields: (x,y,z,radius,size) balls, or ('cyl',x,y,z0,z1,r0,r1,size)"""
        gmsh.model.occ.synchronize(); f=gmsh.model.mesh.field; ids=[]
        for q in fields:
            if q[0]=='cyl':
                _,x,y,z0,z1,r0,r1,hh=q; e=f'{hh}+({h}-{hh})*Min(1,Max(0,Max(Max({z0}-z,z-{z1}),Max({r0}-sqrt((x-({x}))^2+(y-({y}))^2),sqrt((x-({x}))^2+(y-({y}))^2)-{r1})))/3)'
            else:
                x,y,z,r,hh=q; e=f'{hh}+({h}-{hh})*Min(1,Max(0,sqrt((x-({x}))^2+(y-({y}))^2+(z-({z}))^2)-{r})/3)'
            i=f.add('MathEval'); f.setString(i,'F',e); ids.append(i)
        if ids: i=f.add('Min'); f.setNumbers(i,'FieldsList',ids); f.setAsBackgroundMesh(i)
        o=gmsh.option.setNumber; o('Mesh.MeshSizeMax',h); o('Mesh.MeshSizeFromCurvature',curv); o('Mesh.MeshSizeExtendFromBoundary',0); o('Mesh.MeshSizeFromPoints',0); o('Mesh.Algorithm3D',1); o('Mesh.ElementOrder',2); o('Mesh.HighOrderOptimize',0); o('Mesh.SecondOrderLinear',0)
        gmsh.model.mesh.generate(3); 
        t,c,_=gmsh.model.mesh.getNodes(); s.xyz=np.zeros((int(t.max())+1,3)); s.xyz[t.astype(int)]=c.reshape(-1,3); s.nids=t.astype(int); s.el={}
        n=1
        for k,(v,m) in s.vol.items():
            L=[]
            for d,tg in v:
                et,_,en=gmsh.model.mesh.getElements(3,tg)
                for a,b in zip(et,en):
                    if a==11: L.append(b.reshape(-1,10).astype(int))
            E=np.vstack(L); E=E[:,[0,1,2,3,4,5,6,7,9,8]]; s.el[k]=(np.arange(n,n+len(E)),E); n+=len(E)
        used=np.unique(np.concatenate([e.ravel() for _,e in s.el.values()])); s.used=used
        # negative jacobian check on corners
        for k,(i,E) in s.el.items():
            p=s.xyz[E[:,:4]]; j=np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),p[:,3]-p[:,0]); assert (j>0).all(),k
        # straighten mid-side nodes of elements whose curved mapping folds
        prs=np.array([(0,1),(1,2),(0,2),(0,3),(1,3),(2,3)])
        pts=[(0,0,0),(1,0,0),(0,1,0),(0,0,1),(.5,0,0),(.5,.5,0),(0,.5,0),(0,0,.5),(.5,0,.5),(0,.5,.5)]+[(a,b,c) for a,b,c in [(.1381966,)*3,(.5854102,.1381966,.1381966),(.1381966,.5854102,.1381966),(.1381966,.1381966,.5854102)]]
        def dN(r,t,u):
            L=[1-r-t-u,r,t,u]; g=[(-1,-1,-1),(1,0,0),(0,1,0),(0,0,1)]; o=[tuple((4*L[i]-1)*g[i][k] for k in range(3)) for i in range(4)]
            for i,j in prs: o.append(tuple(4*(L[i]*g[j][k]+L[j]*g[i][k]) for k in range(3)))
            return np.array(o)
        DN=np.array([dN(*q) for q in pts]); fixed=0
        for it in range(6):
            nb=0
            for k,(i,E) in s.el.items():
                p=s.xyz[E]; J=np.linalg.det(np.einsum('qnk,enj->eqkj',DN,p)); c=np.linalg.det(p[:,1:4]-p[:,:1]); bad=(J.min(1)<.15*c)
                nb+=bad.sum()
                for e in E[bad]:
                    for (a,b),mid in zip(prs,e[4:]): s.xyz[mid]=(s.xyz[e[a]]+s.xyz[e[b]])/2
            fixed+=nb
            if nb==0: break
        print(f'  straightened {fixed} elements',end='; ')
        print(f'{s.name}: {len(used)} nodes, {n-1} C3D10',flush=True)
    def tris(s,pred,key=None):
        """boundary 6-node triangles on faces whose midpoint sample satisfies pred(x,y,z)"""
        out=[]; vols=[x for k in ([key] if key else s.vol) for x in s.vol[k][0]]
        faces=set(abs(t) for _,t in gmsh.model.getBoundary(vols,combined=False,oriented=False))
        for t in faces:
            et,_,en=gmsh.model.mesh.getElements(2,t)
            for a,b in zip(et,en):
                if a==9:
                    T=b.reshape(-1,6).astype(int); c=s.xyz[T[:,:3]].mean(1); m=pred(c[:,0],c[:,1],c[:,2]); out.append(T[m])
        return np.vstack(out)
    def nodes(s,pred,key=None): return np.unique(s.tris(pred,key))
    def traction(s,T,fn,scale=True,target=None):
        """consistent nodal loads from traction fn(p)->vec array. returns total force and moment. target: (axis component idx, value) to rescale"""
        X=s.xyz[T]; acc=np.zeros((len(T),6,3)); 
        for a,b,w in G:
            c=1-a-b; N=np.array([c*(2*c-1),a*(2*a-1),b*(2*b-1),4*a*c,4*a*b,4*b*c])
            da=np.array([-(4*c-1),4*a-1,0,4*(c-a),4*b,-4*b]); db=np.array([-(4*c-1),0,4*b-1,-4*a,4*a,4*(c-b)])
            p=np.einsum('i,kij->kj',N,X); J=np.linalg.norm(np.cross(np.einsum('i,kij->kj',da,X),np.einsum('i,kij->kj',db,X)),axis=1)
            acc+=(w*.5*J)[:,None,None]*N[None,:,None]*fn(p)[:,None,:]
        F=np.zeros_like(s.xyz); np.add.at(F,T.ravel(),acc.reshape(-1,3)); return F
    def add(s,case,F):
        s.cload[case]=s.cload.get(case,0)+F
    def total(s,F): return F.sum(0), np.cross(s.xyz,F).sum(0)
    def fix(s,nodes,d1=1,d2=3): s.bc.append((nodes,d1,d2))
    def write(s,path):
        with open(path+'.inp','w') as f:
            f.write('*NODE,NSET=NALL\n'); [f.write('%d,%.9g,%.9g,%.9g\n'%(i,*s.xyz[i])) for i in s.used]
            for k,(i,E) in s.el.items():
                f.write(f'*ELEMENT,TYPE=C3D10,ELSET=E{k}\n'); [f.write(','.join(map(str,(a,*r)))+'\n') for a,r in zip(i.tolist(),E.tolist())]
            for m,(E,n) in MAT.items(): f.write(f'*MATERIAL,NAME={m}\n*ELASTIC\n{E},{n}\n')
            for k,(v,m) in s.vol.items(): f.write(f'*SOLID SECTION,ELSET=E{k},MATERIAL={m}\n')
            allb=np.unique(np.concatenate([b[0] for b in s.bc])); f.write('*NSET,NSET=NFIX\n'); [f.write('%d,\n'%i) for i in allb]
            f.write('*BOUNDARY\n'); 
            for nn,a,b in s.bc: [f.write('%d,%d,%d\n'%(i,a,b)) for i in nn]
            f.write(s.extra)
            for c,F in s.cload.items():
                f.write('*STEP\n*STATIC\n*CLOAD,OP=NEW\n'); nz=np.argwhere(np.abs(F)>1e-12); [f.write('%d,%d,%.9g\n'%(i,j+1,F[i,j])) for i,j in nz]
                f.write('*NODE FILE\nU\n*EL FILE\nS\n*NODE PRINT,NSET=NFIX,TOTALS=YES\nRF\n*END STEP\n')
    def solve(s,path):
        s.write(path); t=time.time(); e=dict(os.environ,OMP_NUM_THREADS='2'); r=subprocess.run(['flock','/tmp/fe.lock','ccx',os.path.basename(path)],cwd=os.path.dirname(path),env=e,capture_output=True,text=True)
        if 'Job finished' not in r.stdout: print(r.stdout[-1500:]); raise SystemExit('ccx failed')
        U,S=readfrd(path+'.frd',len(s.xyz)); rf=[ [float(x) for x in l.split()] for l in open(path+'.dat') if len(l.split())==3 and l.split()[0][-1].isdigit()]
        blk=[]
        for l in open(path+'.dat'):
            if l.strip().startswith('forces'): blk.append([])
            elif len(l.split())==4 and blk: blk[-1].append([float(x) for x in l.split()])
        rm=[np.cross(s.xyz[np.array(b)[:,0].astype(int)],np.array(b)[:,1:]).sum(0)/1e3 for b in blk if b]
        for i,(c,F) in enumerate(s.cload.items()):
            f0,_=s.total(F); print(f'  {c}: applied {np.round(f0,2)}  reaction {np.round(rf[i],2)}; moment Nm applied {np.round(s.total(F)[1]/1e3,2)} reaction {np.round(rm[i],2)}  ({time.time()-t:.0f}s)',flush=True)
        os.remove(path+'.frd'); return U,S
    def close(s): gmsh.finalize()
def readfrd(p,n):
    U=[];S=[];cur=None
    for l in open(p):
        if l.startswith(' -4'):
            k=l.split()[1]; cur=None
            if k=='DISP': cur=np.full((n,3),np.nan); U.append(cur)
            elif k=='STRESS': cur=np.full((n,6),np.nan); S.append(cur)
        elif l.startswith(' -1') and cur is not None:
            i=int(l[3:13]); m=cur.shape[1]; cur[i]=[float(l[13+12*j:25+12*j]) for j in range(m)]
        elif l.startswith(' -3'): cur=None
    return U,S
def vm(s): return np.sqrt(.5*((s[...,0]-s[...,1])**2+(s[...,1]-s[...,2])**2+(s[...,2]-s[...,0])**2)+3*(s[...,3]**2+s[...,4]**2+s[...,5]**2))
def p1(s):
    A=np.zeros(s.shape[:-1]+(3,3)); A[...,0,0],A[...,1,1],A[...,2,2]=s[...,0],s[...,1],s[...,2]; A[...,0,1]=A[...,1,0]=s[...,3]; A[...,1,2]=A[...,2,1]=s[...,4]; A[...,0,2]=A[...,2,0]=s[...,5]
    return np.linalg.eigvalsh(np.nan_to_num(A))
def peak(m,S,nodes,label,k=1):
    v=vm(S[nodes]); o=np.argsort(-v); done=[]
    for i in o:
        x=m.xyz[nodes[i]]
        if all(np.linalg.norm(x-d)>3 for d in done):
            done.append(x); e=p1(S[nodes[i]]); print('    %-26s vM %.0f  p1 %.0f p3 %.0f at r=%.2f ang=%.1f z=%.2f (%.2f,%.2f)'%(label,v[i],e[2],e[0],np.hypot(x[0],x[1]),np.degrees(np.arctan2(x[1],x[0])),x[2],x[0],x[1]),flush=True)
        if len(done)>=k: break
    return v[o[0]]
