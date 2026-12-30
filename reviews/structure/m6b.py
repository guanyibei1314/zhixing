# quarter sector (-45..45 deg) of output carrier + pin + support ring, cyclic symmetry. mode: bond | press
import sys; from fe2 import *
h,hf,mode=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]; delta=float(sys.argv[4]) if len(sys.argv)>4 else 0; plast=len(sys.argv)>5
m=M('m6'); occ=gmsh.model.occ
Q='/home/claude/redteam-3253/r4/exports/'
m.step('car',Q+'output_carrier.step','al'); m.step('pin',Q+'pin2.step','pin',move=(19.5,0,44.6)); m.step('sup',Q+'support_ring.step','al')
sh=occ.addCylinder(0,0,44.0,0,0,.12,40); o,_=occ.cut(m.vol['car'][0],[(3,sh)]); m.vol['car'][0]=[x for x in o if x[0]==3]   # 0.02 gap: ring touches the posts only through dowels
ax,ay=26.5*np.cos(np.radians(39.25)),26.5*np.sin(np.radians(39.25)); m.vol['d1']=[[(3,occ.addCylinder(ax,ay,42,0,0,2.1,2))],'pin']; m.vol['d2']=[[(3,occ.addCylinder(ax,ay,44.1,0,0,5.9,2))],'pin']
def wedge(): 
    w=occ.addCylinder(0,0,30,0,0,45,60,angle=np.pi/2); occ.rotate([(3,w)],0,0,0,0,0,1,-np.pi/4); return [(3,w)]
for k in ('car','sup'):
    o,_=occ.intersect(m.vol[k][0],wedge()); m.vol[k][0]=[x for x in o if x[0]==3]
if mode=='bond': m.glue()
else:
    G1=['pin','sup','d1','d2','car']; allv=sum((m.vol[k][0] for k in ('pin','sup','d1')),[]); o,mp=occ.fragment(allv,[]); 
    print('  parts',[len(x) for x in mp]); m.vol['pin'][0]=mp[0]; m.vol['sup'][0]=[x for x in mp[1] if x not in mp[0] and x not in mp[2]]; m.vol['d1'][0]=mp[2]
    o,mp=occ.fragment(m.vol['d1'][0]+m.vol['d2'][0],[]); m.vol['d1'][0]=mp[0]; m.vol['d2'][0]=mp[1]
    # glue only the dowel wall to the post: fragment with the carrier, pin stays separate
    o,mp=occ.fragment(m.vol['d2'][0]+m.vol['car'][0],[]); m.vol['d2'][0]=mp[0]; m.vol['car'][0]=[x for y in mp[1:] for x in y if x not in mp[0]]; occ.synchronize()
# periodic faces
def plane(sgn):
    r=[]
    for _,t in gmsh.model.getEntities(2):
        b=np.array(gmsh.model.occ.getCenterOfMass(2,t)); bb=gmsh.model.getBoundingBox(2,t)
        if gmsh.model.getType(2,t)=='Plane' and abs(b[1]-sgn*b[0])<1e-4 and bb[5]-bb[2]>1e-3:
            nrm=gmsh.model.getNormal(t,gmsh.model.getParametrization(2,t,b)); 
            if abs(nrm[2])<1e-6: r.append((t,b))
    return r
A,B=plane(-1),plane(1); pairs=[]
for t,b in B:
    c=[(np.linalg.norm(np.array([-q[1],q[0],q[2]])-b),s) for s,q in A]; d,s0=min(c); assert d<1e-3; pairs.append((t,s0))
R=[0,-1,0,0, 1,0,0,0, 0,0,1,0, 0,0,0,1]
gmsh.model.mesh.setPeriodic(2,[p[0] for p in pairs],[p[1] for p in pairs],R)
D=(12*np.cos(np.pi/4),12*np.sin(np.pi/4))
gmsh.option.setNumber('Mesh.Algorithm',5)
for cv in (12,10,8,14,16):
    try: m.mesh(h,[('cyl',19.5,0,55.6,57.4,3.0,5.2,hf),('cyl',19.5,0,57.4,64.3,3.4,4.4,hf*1.5),('cyl',ax,ay,42,50,0,2.6,.8),(26.5*np.cos(np.radians(37.5)),-26.5*np.sin(np.radians(37.5)),42.5,3.6,.4),(26.4*np.cos(.6),26.4*np.sin(.6),55.8,3.5,.55),(26.4*np.cos(.6),-26.4*np.sin(.6),55.8,3.5,.55)],curv=cv); break
    except Exception as x: print('  retry',cv,str(x)[:70]); gmsh.model.mesh.clear()
X=m.xyz; used=set(m.used.tolist()); eq=[]; sl=set()
for a,b in pairs:
    _,n,nm,_=gmsh.model.mesh.getPeriodicNodes(2,a,True)
    for i,j in zip(n.astype(int),nm.astype(int)):
        if i in sl or i==j: continue
        assert np.linalg.norm(np.array([-X[j][1],X[j][0],X[j][2]])-X[i])<2e-2
        sl.add(i); eq+= [f'*EQUATION\n2\n{i},1,1.,{j},2,1.\n*EQUATION\n2\n{i},2,1.,{j},1,-1.\n*EQUATION\n2\n{i},3,1.,{j},3,-1.\n']
top=m.nodes(lambda x,y,z:(z>66.999)&(np.hypot(x,y)<24.4),'car'); top=np.array([i for i in top if i not in sl]); m.fix(top)
c0=np.array([19.5,0]); T=m.tris(lambda x,y,z:(np.hypot(x-19.5,y)>5.4)&(np.hypot(x-19.5,y)<6.01)&(z>45.1)&(z<55.1),'pin')
def needle(sg):
    F=m.traction(T,lambda p:np.c_[0*p[:,0],np.clip(-sg*(p[:,1])/6,0,None)*sg,0*p[:,0]]); return F*(1794.9/np.linalg.norm(F.sum(0)))
Fp,Fm=needle(1),needle(-1); print('  sector torque x4 = %.2f N·m'%(4*m.total(Fp)[1][2]/1e3))
E0='/home/claude/redteam-3253/fe/m6_%s_%g_%g%s'%(mode,hf,delta,'p' if plast else '')
if mode=='bond':
    m.extra=''.join(eq); m.add('T140',Fp)
    U,S=m.solve(E0); cases=['T140']
else:
    # contact surfaces as element faces
    def surf(name,key,pred):
        T3=m.tris(pred,key); idx={tuple(sorted(t[:3])) for t in T3.tolist()}; i,E=m.el[key]; out=[]
        for f,(a,b,c) in enumerate(((0,1,2),(0,3,1),(1,3,2),(2,3,0))):
            for e,t in zip(i,np.sort(E[:,[a,b,c]],1).tolist()):
                if tuple(t) in idx: out.append(f'{e},S{f+1}\n')
        assert out,name; return f'*SURFACE,NAME={name}\n'+''.join(out)
    hole=lambda x,y,z:(np.hypot(x-19.5,y)<4.2)&(z>56.74)&(z<64.05)
    neck=lambda x,y,z:(np.hypot(x-19.5,y)>3.3)&(np.hypot(x-19.5,y)<4.6)&(z>56.0)&(z<63.88)
    fa=lambda x,y,z:(abs(z-55.85)<1e-3)&(np.hypot(x-19.5,y)<6.3)
    x=''.join(eq)+surf('SH','car',hole)+surf('SN','pin',neck)+surf('SF','car',fa)+surf('SB','pin',fa)+surf('SD','d2',lambda x,y,z:(abs(z-44.1)<1e-3)&(np.hypot(x-ax,y-ay)<2.01))
    x+='*SURFACE INTERACTION,NAME=SI\n*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR\n2.E6,1.\n*FRICTION\n0.12,1.E5\n*CONTACT PAIR,INTERACTION=SI,TYPE=SURFACE TO SURFACE\nSN,SH\nSB,SF\n'
    hot=np.unique(m.el['pin'][1]); hot=hot[X[hot][:,2]>56.6]; x+='*NSET,NSET=HOT\n'+''.join(f'{i},\n' for i in hot)+'*INITIAL CONDITIONS,TYPE=TEMPERATURE\nNALL,0.\n'
    m.extra=x; m.write(E0); s=open(E0+'.inp').read(); s=s[:s.index('*STEP')] if '*STEP' in s else s
    s=s.replace('*MATERIAL,NAME=pin\n*ELASTIC\n210000.0,0.3\n','*MATERIAL,NAME=pin\n*ELASTIC\n210000.0,0.3\n*EXPANSION,TYPE=ORTHO\n%.8g,%.8g,0.\n'%(delta/8e3,delta/8e3))
    if plast: s=s.replace('*MATERIAL,NAME=al\n*ELASTIC\n71700.0,0.33\n','*MATERIAL,NAME=al\n*ELASTIC\n71700.0,0.33\n*PLASTIC\n480.,0.\n540.,0.02\n600.,0.1\n')
    def cl(F): return '*CLOAD,OP=NEW\n'+''.join('%d,%d,%.9g\n'%(i,j+1,F[i,j]) for i,j in np.argwhere(np.abs(F)>1e-12)) if F is not None else ''
    out='*NODE FILE\nU\n*EL FILE\nS\n*CONTACT FILE\nCDIS,CSTR\n*NODE PRINT,NSET=NFIX,TOTALS=ONLY\nRF\n*NODE PRINT,NSET=NFIX\nRF\n*SECTION PRINT,SURFACE=SD,NAME=SDP\nSOF\n*END STEP\n'
    cases=[('press',None),('press+140',Fp),('press+322',2.3*Fp)]
    for n,F in cases: s+='*STEP,INC=60\n*STATIC\n1.,1.,1e-3,1.\n'+('*TEMPERATURE\nNALL,0.\nHOT,1.\n' if n=='press' else '')+cl(F)+out
    open(E0+'.inp','w').write(s); t=time.time()
    r=subprocess.run(['flock','/tmp/fe.lock','ccx',os.path.basename(E0)],cwd=os.path.dirname(E0),env=dict(os.environ,OMP_NUM_THREADS='2'),capture_output=True,text=True); print('  ccx',round(time.time()-t),'s','ok' if 'Job finished' in r.stdout else r.stdout[-600:])
    U,S=readfrd(E0+'.frd',len(X)); 
    # keep last increment of each step: read times
    print('  result blocks',len(U)); st=[]; 
    for l in open(E0+'.sta'):
        q=l.split(); 
        if len(q)>=6 and q[0].isdigit(): st.append(int(q[0]))
    last=[max(i for i,v in enumerate(st) if v==k) for k in sorted(set(st))]; print('  increments',len(st)); 
    if len(U)==len(st): U=[U[i] for i in last]; S=[S[i] for i in last]
    cases=[c[0] for c in cases]; os.remove(E0+'.frd')
    blk=[];on=False
    for l in open(E0+'.dat'):
        if l.strip().startswith('forces'): blk.append([]); on=True
        elif l.strip().startswith('total'): on=False
        elif on and len(l.split())==4: blk[-1].append([float(q) for q in l.split()])
    blk=[np.array(b) for b in blk if b]; blk=[blk[i] for i in last] if len(blk)==len(st) else blk
    print('  torque balance x4 (N·m): '+', '.join('%s react %.2f'%(c,4*np.cross(X[b[:,0].astype(int)],b[:,1:])[:,2].sum()/1e3) for c,b in zip(cases,blk)))
hw=m.nodes(lambda x,y,z:(np.hypot(x-19.5,y)<4.2)&(z>56.74)&(z<64.05),'car'); thin=hw[(X[hw][:,0]>23.2)]
back=m.nodes(lambda x,y,z:(z<57.0)&(np.hypot(x-19.5,y)>4.2),'car')
fil=m.nodes(lambda x,y,z:(np.hypot(x-19.5,y)<4.85)&(z>55.8)&(z<57.0),'pin'); allp=np.unique(m.el['pin'][1]); sup=np.unique(m.el['sup'][1])
jr=m.nodes(lambda x,y,z:(np.hypot(x,y)>24.8)&(np.hypot(x,y)<25.01)&(z>57.45)&(z<65.2),'car')
for c,u,s in zip(cases,U,S):
    print(' case',c); peak(m,s,hw,'carrier Ø8 hole wall'); peak(m,s,hw[(X[hw][:,2]>57.25)],'hole wall >0.5 below mouth')
    v=vm(s[hw]); q=hw[X[hw][:,2]>58]; pr=np.array([p1(s[i])[2] for i in q]); print('    hole hoop p1: median %.0f, 95%% %.0f MPa (z>58)'%(np.median(pr),np.percentile(pr,95)))
    peak(m,s,back,'carrier back/countersink'); peak(m,s,fil,'pin neck fillet'); peak(m,s,sup,'support ring')
    ur=(u[jr][:,0]*X[jr][:,0]+u[jr][:,1]*X[jr][:,1])/np.hypot(*X[jr][:,:2].T)*1e3; print('    journal Ø50 radial move um: max %.1f at %.0f deg, min %.1f'%(ur.max(),np.degrees(np.arctan2(*X[jr[ur.argmax()]][1::-1])),ur.min()))
    q=[]
    for z0 in (45.1,55.1):
        ax=allp[(abs(X[allp][:,2]-z0)<.9)]; q.append(u[ax].mean(0)*1e3)
    print('    pin tilt tangential %.2f mrad radial %.2f mrad; tip tang move %.1f um'%((q[0][1]-q[1][1])/10,(q[0][0]-q[1][0])/10,q[0][1]))
    post=m.nodes(lambda x,y,z:(z<56.3)&(np.hypot(x,y)>20.5)&(np.hypot(x-19.5,y)>9.5),'car')
    peak(m,s,post[(X[post][:,2]>53.5)],'post root',2); peak(m,s,post[(X[post][:,2]<53)],'post, dowel end'); dn=np.unique(np.r_[m.el['d1'][1].ravel(),m.el['d2'][1].ravel()]); peak(m,s,dn,'post dowel'); pf=allp[X[allp][:,2]>57.2]
import re; txt=open(E0+'.dat').read(); i=[q.start() for q in re.finditer('SDP',txt.upper())]; print('  section print:'); [print('   ',' '.join(txt[k:k+420].split())[:330]) for k in i]
m.close()
