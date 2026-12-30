"""Carrier + pin + rear ring, 90 deg cyclic sector. Exact frictionless contact by active set: every iteration is a linear CalculiX run
with matching nodes and n.(u_pin-u_carrier)=interference on closed nodes only; opens where the normal stress is tensile, closes where parts overlap."""
import cadquery as cq,numpy as np,sys,json,argparse,os
from fe import *
from scipy.spatial import cKDTree
ap=argparse.ArgumentParser(); A=ap.add_argument
A('job');A('--h',type=float,default=.6);A('--T',type=float,default=280);A('--Kg',type=float,default=1.15);A('--intf',type=float,default=0.,help='diametral interference mm');A('--step',default='step5');A('--brg',type=int,default=0);A('--plastic',type=int,default=0);A('--noring',type=int,default=0);A('--it',type=int,default=14);A('--bond',type=int,default=0);A('--Fr',type=float,default=0);A('--pinlen',type=float,default=0);A('--glue_dowel',type=int,default=0);A('--max',type=int,default=150000);A('--ccx',type=int,default=0);A('--post',type=int,default=0,help='two-sided carrier: 1 posts tied to ring, 2 posts joined by a dowel only');A('--steps',default='0,0.5,1,0');A('--zc',type=float,default=50.1);A('--plate',type=float,default=0.,help='shank plate 8 mm in contact; value = preload per M4 [N]');A('--e',type=float,default=0.,help='load centre shift along s');A('--scr',type=float,default=850.);A('--needle',type=float,default=10.)
a=ap.parse_args(); P4R=17.; RD=13.; rD=3.; AD=(25,-25); PA=np.radians(39.25); PC=(26.5*np.cos(PA),26.5*np.sin(PA)); SA=np.radians(-38.25)
W=cq.Workplane; box=W('XY').polyline([(0,0),(60,-60),(60,60)]).close().extrude(90)
g=lambda n:cq.importers.importStep(a.step+'/%s.step'%n)
def geometry():
    car=g('output_carrier')
    for t in AD: car=car.cut(W('XY',origin=(17*np.cos(np.radians(t)),17*np.sin(np.radians(t)),59)).circle(2.45).extrude(9))
    car=car.intersect(box).val(); ring=g('support_ring').intersect(box).val(); pin=g('pin20').translate((19.5,0,44.6)).val()
    dw=[W('XY',origin=(0,0,59)).pushPoints([(RD*np.cos(t),RD*np.sin(t))]).circle(rD).extrude(14 if a.plate else 8).intersect(box).val() for t in(np.pi/4,-np.pi/4)]
    if a.post:
        R0=29.5; g_=13.8
        sh=W('XY',origin=(0,0,55.85)).circle(R0).circle(20).extrude(1.55).intersect(box); car=cq.Workplane(car).union(sh)
        reg=W('XY',origin=(0,0,44.35)).circle(R0).circle(17.0).extrude(11.6)
        for t in(0,90,180,270): reg=reg.cut(W('XY',origin=(19.5*np.cos(np.radians(t)),19.5*np.sin(np.radians(t)),44)).circle(g_).extrude(13))
        global post_area; post_area=reg.faces('<Z').vals()[0].Area()
        car=car.union(reg.intersect(box)).val()
        rg=W('XY',origin=(0,0,41.9)).circle(R0).circle(20).extrude(2.45).intersect(box)
        for t in(0,): rg=rg.cut(W('XY',origin=(19.5,0,41)).circle(6).extrude(4))
        rg=rg.cut(reg.translate((0,0,0)))
        # ring: fill its 45 deg relief holes where the posts land, rim out to R0
        ring=cq.Workplane(ring).union(rg).union(W('XY',origin=(0,0,41.9)).pushPoints([(21.5/2**.5,21.5/2**.5),(21.5/2**.5,-21.5/2**.5)]).circle(4.6).extrude(2.45).intersect(box).cut(W('XY',origin=(19.5,0,41)).circle(6).extrude(4))).val()
    s=[car,pin,ring]+dw
    if a.brg: s.append(W('XY',origin=(0,0,57.4)).circle(28.8).circle(25).extrude(8).intersect(box).val())
    if a.plate:
        pl=W('XY',origin=(0,0,67)).circle(24).circle(7.2).extrude(8).intersect(box)
        for t in(np.pi/4,-np.pi/4): pl=pl.cut(W('XY',origin=(RD*np.cos(t),RD*np.sin(t),67)).circle(rD).extrude(6))
        s.append(pl.val())
    s.append(W('XY',origin=(*PC,40)).circle(2.).extrude(10.).val())
    return s
def sz(x,y,z):
    r=np.hypot(x-19.5,y); u=np.degrees(np.arctan2(abs(y),x-19.5)); side=max(0,abs(u-90)-55)*.07
    d=np.sqrt(max(0,abs(r-4)-.35)**2+max(0,z-57.5,56.1-z)**2+side**2); d2=np.sqrt(max(0,abs(r-4)-.2)**2+max(0,z-64.2,56.-z)**2)
    rp=np.hypot(x-PC[0],y-PC[1]); d3=np.sqrt(max(0,abs(rp-2)-.25)**2+max(0,abs(z-44.1)-1.2)**2); d4=max(0,abs(np.hypot(np.hypot(x,abs(y))*0+x-RD/2**.5,abs(y)-RD/2**.5)-rD)-.3)+max(0,65.8-z)*.6+max(0,z-68.2)*.6
    return min(a.h+.42*d,max(2*a.h,.55)+.42*d2,1.3*a.h+.42*d3,1.6*a.h+.42*d4)
isL=lambda c,t:(-1 if abs(c[1]+c[0])<1e-3 else 1 if abs(c[1]-c[0])<1e-3 else 0)
m=Mesh([('v',geometry())],sz,a.h,1.7,cyc=(np.pi/2,isL)); nm=dict(car='v0',pin='v1',ring='v2',d1='v3',d2='v4',**({'brg':'v5'} if a.brg else {}),**({'late':'v%d'%(5+a.brg)} if a.plate else {}),post='v%d'%(5+a.brg+(a.plate>0)))
print(a.job,'nodes',len(m.nid),'straightened',m.nfix,'mesh %.0fs'%m.time,flush=True); assert len(m.nid)<a.max,len(m.nid)
# --- split the shared nodes at contact interfaces
pairs=[]     # (slave copy id, carrier id, normal from carrier outwards into the other part, tag)
nx=m.nid.max()+1; newx=[]; carn=set(np.unique(m.el['v0']).tolist())
def split(others,tag,tests,base='v0'):
    """copy interface nodes of 'others' and list pairs per test (surface normal function)"""
    global nx
    on=set(np.unique(np.vstack([m.el[nm[o]] for o in others])).tolist()); sh=sorted(on&set(np.unique(m.el[base]).tolist())); mp={}
    for n in sh: mp[n]=nx; newx.append(m.P(n)); nx+=1
    for o in others:
        q=m.el[nm[o]]; f=np.vectorize(lambda n:mp.get(n,n)); m.el[nm[o]]=f(q)
    for n in sh:
        for nf in tests:
            v=nf(m.P(n))
            if v is not None: pairs.append((mp[n],n,v,tag)); break
    return mp
def hole(cx,cy,R,z0):
    def t(p):
        r=np.hypot(p[0]-cx,p[1]-cy)
        return np.array([-(p[0]-cx)/r,-(p[1]-cy)/r,0.]) if abs(r-R)<2e-3 and p[2]>z0-1e-6 else None
    return t
tie=[]
def ringpost(p):
    return None
mpin=split(['pin','ring'],'pin',[hole(19.5,0,4,56.7),lambda p:np.array([0,0,-1.]) if abs(p[2]-55.85)<1e-4 else None,lambda p:np.array([0,0,-1.]) if abs(p[2]-44.1)<1e-4 else None]) 
if a.post:
    for n,c in mpin.items():
        q=m.P(n)
        if abs(q[2]-44.35)<1e-4:
            rp=np.hypot(abs(q[0])-25.5/2**.5,abs(q[1])-25.5/2**.5)
            if a.post==1 or rp<2.0: tie.append((c,n))
    print('post area %.1f mm2 each, tied nodes %d'%(post_area,len(tie)))
s2=2**.5
if a.plate:
    # plate against carrier face, then dowels against the plate (plate plays the carrier's part)
    hd=hole(RD/s2,RD/s2,rD,59.),hole(RD/s2,-RD/s2,rD,59.)
    split(['late'],'face',[lambda p:np.array([0,0,1.]) if abs(p[2]-67)<1e-4 and np.hypot(abs(p[0])-RD/s2,abs(p[1])-RD/s2)>rD-1e-3 else None])
md=split(['d1','d2'],'dow',[hole(RD/s2,RD/s2,rD,59.),hole(RD/s2,-RD/s2,rD,59.),lambda p:None])
if a.plate: split(['d1','d2'],'dop',[hole(RD/s2,RD/s2,rD,67.),hole(RD/s2,-RD/s2,rD,67.),lambda p:None],base=nm['late'])
split(['post'],'pdc',[hole(*PC,2.,44.1),lambda p:None]); split(['post'],'pdr',[hole(*PC,2.,39.9),lambda p:None],base=nm['ring'])
if a.brg: split(['brg'],'brg',[lambda p:np.array([p[0],p[1],0])/np.hypot(p[0],p[1]) if abs(np.hypot(p[0],p[1])-25)<2e-3 else None])
m.nid=np.r_[m.nid,np.arange(nx-len(newx),nx)]; m.x=np.vstack([m.x,newx]); m.ix=np.zeros(nx+5,int); m.ix[m.nid]=np.arange(len(m.nid))
used=np.unique(np.vstack(list(m.el.values()))); keep=np.isin(m.nid,used); m.nid=m.nid[keep]; m.x=m.x[keep]; m.ix[:]=0; m.ix[m.nid]=np.arange(len(m.nid))
own={}
for k,v in nm.items():
    if v in m.el:
        for n in np.unique(m.el[v]): own.setdefault(int(n),'x' if k=='post' else k[:1])
lo=m.nid[abs(m.x[:,1]+m.x[:,0])<1e-6]; hi=m.nid[abs(m.x[:,1]-m.x[:,0])<1e-6]; prs=[]
for part in set(own.values()):
    L=[n for n in lo if own[n]==part]; H=[n for n in hi if own[n]==part]; assert len(L)==len(H),(part,len(L),len(H))
    if L: d,i=cKDTree(m.P(np.array(H))).query(rot(m.P(np.array(L)),np.pi/2)); assert d.max()<1e-4,d.max(); prs+=[(L[k],H[i[k]]) for k in range(len(L)) if L[k]!=H[i[k]]]
his=set(h for l,h in prs); fixd=[int(n) for n in m.nid if (own[n]=='l' and m.P(n)[2]>74.999 if a.plate else own[n]=='d' and m.P(n)[2]>66.999)]; fs=set(fixd)
face=[int(n) for n in m.nid if own[n]=='c' and abs(m.P(n)[2]-67)<1e-6 and np.hypot(*m.P(n)[:2])>7.2 and n not in his and not a.plate]
pairs=[p for p in pairs if p[1] not in his]
if a.noring: # rear ring removed from the stiffness
    pass
# --- loads
P=a.T*1e3/(4*19.5)*a.Kg; X=m.x; 
def tri_on(vol,test):
    out=[]
    for i,j,l,p,q,r in((0,1,2,4,5,6),(0,3,1,7,8,4),(1,3,2,8,9,5),(2,3,0,9,7,6)):
        T=m.el[vol][:,[i,j,l,p,q,r]]; C=m.x[m.ix[T]]; k=test(C); T=T[k]; op=m.x[m.ix[m.el[vol][k]]].mean(1); c=C[k]; n=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]); fl=np.einsum('ij,ij->i',n,c[:,:3].mean(1)-op)<0; T[fl]=T[fl][:,[0,2,1,5,4,3]]; out.append(T)
    return np.vstack(out)
Tb=tri_on(nm['pin'],lambda C:(np.abs(np.hypot(C[...,0]-19.5,C[...,1])-6).max(1)<2e-3)&(C[...,2].max(1)>44.4)|((np.abs(np.hypot(C[...,0]-19.5,C[...,1])-6).max(1)<2e-3)))
m.sf['L']=dict(tri=Tb)
F=m.load(['L'],lambda x,n:np.where((np.abs(x[:,2:3]-a.zc)<a.needle/2)&(n[:,1:2]<0),np.clip(1+12*a.e/a.needle**2*(x[:,2:3]-a.zc),0,None),0.)*np.abs(n[:,1:2])*np.array([[0,1.,0]])); F[:,[0,2]]=0; F*=P/F[:,1].sum(); zc=(F[:,1]*X[:,2]).sum()/P
Fpre=np.zeros_like(F)
if a.plate:
    for t in AD:
        cx,cy=(P4R*np.cos(np.radians(t)),P4R*np.sin(np.radians(t))); Tk=tri_on(nm['car'],lambda C:(np.abs(np.hypot(C[:,:3,0]-cx,C[:,:3,1]-cy)-2.45).max(1)<5e-3)&(C[...,2].min(1)>60.5)); m.sf['K']=dict(tri=Tk); f=m.load(['K'],lambda x,n:np.tile([0,0,1.],(len(x),1))); F+=f*a.plate/f[:,2].sum(); Fpre=Fpre+f*a.plate/f[:,2].sum()
sx,sy=25.9*np.cos(SA),25.9*np.sin(SA)
m.sf['P1']=dict(tri=tri_on(nm['car'],lambda C:(np.abs(np.hypot(C[:,:3,0]-sx,C[:,:3,1]-sy)-1.025).max(1)<5e-3))); m.sf['P2']=dict(tri=tri_on(nm['ring'],lambda C:(np.hypot(C[:,:3,0]-sx,C[:,:3,1]-sy).max(1)<2.7)&(C[...,2].max(1)<41.2)&(C[...,2].max(1)>39.95)))
for nm_,sg in(('P1',-1.),('P2',1.)): f=m.load([nm_],lambda x,n:np.tile([0,0,sg],(len(x),1))); f=f*a.scr/abs(f[:,2].sum()); F+=f; Fpre=Fpre+f
print('pin load %.0f N, centre z %.2f; carrier torque per sector %.1f N·m'%(P,zc,P*19.5/1e3),flush=True)
def write(job,act,plastic=False,scale=1.):
    f=open('run/%s.inp'%job,'w'); f.write('*NODE, NSET=NALL\n'); np.savetxt(f,np.c_[m.nid,m.x],fmt='%d, %.10g, %.10g, %.10g'); D0=int(m.nid.max())+10; f.write('%d,0,0,0\n'%D0)
    for k,v in nm.items():
        if v in m.el and not(a.noring and k=='ring'): q=m.el[v]; f.write('*ELEMENT, TYPE=C3D10, ELSET=E%s\n'%k); np.savetxt(f,np.c_[np.arange(len(q))+m.eid0[v],q],fmt='%d, '*10+'%d')
    f.write('*MATERIAL, NAME=ST\n*ELASTIC\n210000,0.3\n*MATERIAL, NAME=AL\n*ELASTIC\n71700,0.33\n')
    if plastic: f.write('*PLASTIC\n503.,0.\n525.,0.01\n545.,0.03\n572.,0.10\n')
    for k,v in nm.items():
        if v in m.el and not(a.noring and k=='ring'): f.write('*SOLID SECTION, ELSET=E%s, MATERIAL=%s\n'%(k,'AL' if k in('car','ring','late') else 'ST'))
    f.write('*EQUATION\n')
    for i,j in prs:
        if j in fs or (a.noring and own[j]=='r'): continue
        f.write('2\n%d,1,1.,%d,2,1.\n2\n%d,2,1.,%d,1,-1.\n2\n%d,3,1.,%d,3,-1.\n'%(j,i,j,i,j,i))
    for k in np.where(act)[0]:
        s,c,n,tag=pairs[k]; j=int(np.argmax(np.abs(n))); o=[q for q in range(3) if q!=j and abs(n[q])>1e-7]
        T=[(c,j+1,n[j])]+[(c,q+1,n[q]) for q in o]+([] if s in fs else [(s,j+1,-n[j])]+[(s,q+1,-n[q]) for q in o])
        # n.(u_c - u_s) = -g  (n points from carrier into the other part): overlap g pushes the carrier wall back
        gk=a.intf/2 if tag=='pin' and abs(n[2])<.5 else 0.
        if gk: T.append((D0,1,gk))
        f.write('%d\n'%len(T)+''.join('%d,%d,%.9g%s'%(*t,',\n') for t in T).replace(',\n',',',0)[:-2]+'\n')
    f.write('*NSET, NSET=FIX\n'); wr(f,fixd); f.write('*BOUNDARY\nFIX,1,3\n%d,1,1,1.\n%d,2,3\n'%(D0,D0))
    sp1=[int(n) for k in('d1','d2','post') for n in np.unique(m.el[nm[k]])[::9] if n not in his and n not in fs]; e0=max(m.eid0.values())+200000
    for j in(1,2,3):
        f.write('*ELEMENT, TYPE=SPRING1, ELSET=SG%d\n'%j); f.writelines('%d,%d\n'%(e0+(j-1)*len(sp1)+i,n) for i,n in enumerate(sp1)); f.write('*SPRING, ELSET=SG%d\n%d\n0.05\n'%(j,j))
    # axial seat of the pin: one node (press fit), carries no load
    pe=[n for n in m.nid if own[n]=='p' and abs(m.P(n)[2]-63.9)<1e-6]; f.write('%d,3,3\n'%pe[0])
    f.write('*STEP, INC=200\n*STATIC\n%s*CLOAD\n'%('0.2,1.,1e-5,0.25\n' if plastic else '')); cload(f,m,F*scale)
    f.write('*NODE FILE, FREQUENCY=99\nU\n*EL FILE, FREQUENCY=99\nS%s\n*END STEP\n'%(',PEEQ' if plastic else '')); f.close()
def results(job):
    r=frd('run/%s.frd'%job)[-1]; U={int(q[0]):q[1:4] for q in r['DISP']}; S={int(q[0]):q[1:7] for q in r['STRESS']}; return r,U,S
def sn(S,c,n): s=S[c]; M=np.array([[s[0],s[3],s[5]],[s[3],s[1],s[4]],[s[5],s[4],s[2]]]); return n@M@n

import pfe,time
xs=m.x; con={k:m.ix[m.el[v]] for k,v in nm.items() if v in m.el and not(a.noring and k=='ring')}; EL={k:((71700.,.33) if k in('car','ring','late') else (210000.,.3)) for k in con}
t0=time.time(); K=pfe.assemble(xs,[(q,*EL[k]) for k,q in con.items()]); nd=3*len(xs)
# reduction: u = T v  (cyclic slaves eliminated, fixed dofs removed)
fixset={3*m.ix[n]+j for n in fixd for j in range(3)}|{3*m.ix[n]+2 for n in face}; pe=[n for n in m.nid if own[n]=='p' and abs(m.P(n)[2]-63.9)<1e-6]; fixset|={3*m.ix[pe[0]]+2}
usedn=np.zeros(len(xs),bool)
for q in con.values(): usedn[q]=True
fixset|={3*i+j for i in np.where(~usedn)[0] for j in range(3)}
dep={}
for i,j in prs:
    if j in fs: continue
    I,J=3*m.ix[i],3*m.ix[j]; dep[J]=(I+1,-1.);dep[J+1]=(I,1.);dep[J+2]=(I+2,1.)
free=[d for d in range(nd) if d not in fixset and d not in dep]; col={d:k for k,d in enumerate(free)}
R=[d for d in free];C=list(range(len(free)));V=[1.]*len(free)
for q_,(c_,n_) in enumerate(tie):
    pass
for d,(i,c) in dep.items():
    if i in col: R.append(d);C.append(col[i]);V.append(c)
Tm=sp_=__import__('scipy.sparse',fromlist=['x']).csr_matrix((V,(R,C)),shape=(nd,len(free))); KT=(sum_tie:=__import__('scipy.sparse',fromlist=['x'])); Gt=None
if tie:
    rr=np.arange(3*len(tie)); cs=np.array([3*m.ix[c]+j for c,n in tie for j in range(3)]); cn=np.array([3*m.ix[n]+j for c,n in tie for j in range(3)]); Gt=KT.csr_matrix((np.r_[np.ones(len(rr)),-np.ones(len(rr))],(np.r_[rr,rr],np.r_[cs,cn])),shape=(len(rr),nd)); K=K+3e7*(Gt.T@Gt)
K=K+__import__('scipy.sparse',fromlist=['x']).eye(nd,format='csr')*.001
K0=(Tm.T@K@Tm).tocsr(); print('assembled %d dof in %.0fs'%(len(free),time.time()-t0),flush=True)
pf=float(os.environ.get('PEN','3e7')); solve=pfe.Solver(); fv=Tm.T@F.ravel()
g0=np.array([a.intf/2 if p[3]=='pin' and abs(p[2][2])<.5 else 0. for p in pairs]); Pn=np.array([p[2] for p in pairs]); si=np.array([m.ix[p[0]] for p in pairs]); ci=np.array([m.ix[p[1]] for p in pairs]); tg=np.array([p[3] for p in pairs])
np_=len(pairs); G=__import__('scipy.sparse',fromlist=['x']).csr_matrix((np.r_[Pn.ravel(),-Pn.ravel()],(np.tile(np.repeat(np.arange(np_),3),2),np.r_[(3*si[:,None]+np.arange(3)).ravel(),(3*ci[:,None]+np.arange(3)).ravel()])),shape=(np_,nd)); GT=(G@Tm).tocsr()   # gap = G u - g0 ; + open
act=(np.abs(Pn[:,2])<.5)|(tg=='face')|((tg=='pin')&(np.abs(xs[ci,2]-44.1)<1e-3)); hist=[]
def stiff(act): 
    Ga=GT[np.where(act)[0]]; return K0+pf*(Ga.T@Ga), fv+pf*(Ga.T@g0[act])
for it in range(40):
    t0=time.time(); Kc,fc=stiff(act); v=solve(Kc,fc); gap=GT@v-g0; new=np.where(act,gap<0,gap<0); ch=int((new!=act).sum()); hist.append(ch); act_old=act; act=new
    if ch==0 or (it>8 and ch<=3) or it>18: break
u=(Tm@v).reshape(-1,3); print('contact iterations %s, active %d of %d, last solve %.0fs'%(hist,act.sum(),np_,time.time()-t0),flush=True)
lam=np.where(act,-pf*gap,0.); Rf=(K@u.ravel()-F.ravel()+pf*(G[np.where(act)[0]].T@gap[act])).reshape(-1,3); fi=[m.ix[n] for n in fixd]
# reactions at the dowel ends in the sector: torque
tz=(xs[fi,0]*Rf[fi,1]-xs[fi,1]*Rf[fi,0]).sum()/1e3; print('reaction torque at dowels %.2f N·m vs applied %.2f; contact force sums by interface: %s'%(tz,(xs[:,0]*F[:,1]).sum()/1e3,{t:np.round((lam[tg==t][:,None]*Pn[tg==t]).sum(0),1).tolist() for t in set(tg)}))
SS=np.zeros((len(xs),6))
for k,q in con.items(): st_,kk=pfe.nodal_stress(xs,q,u,*EL[k]); SS[kk&((np.abs(SS).max(1)==0)|(k!='ring'))]=st_[kk&((np.abs(SS).max(1)==0)|(k!='ring'))]
np.savez('run/%s.npz'%a.job,nid=m.nid,x=m.x,car=np.unique(m.el['v0']),pin=np.unique(m.el['v1']),ring=np.unique(m.el['v2']),u=u,S=SS,act=act)
from post import post
own_=np.array([own.get(int(n),'x') for n in m.nid]); ps=(own_=='p')&(xs[:,2]>44.5)&(xs[:,2]<55.7); A_=np.c_[np.ones(ps.sum()),xs[ps,2]-50.1]; cf=np.linalg.lstsq(A_,u[ps,1],rcond=None)[0]
cj=(own_=='c')&(np.abs(np.hypot(xs[:,0],xs[:,1])-25)<1e-3); wj=np.mean((xs[cj,0]*u[cj,1]-xs[cj,1]*u[cj,0])/625.); fh=(lam*Pn[:,1])[(tg=='pin')&(np.abs(Pn[:,2])<.5)].sum(); fc_=(lam[:,None]*Pn)[tg=='pdc']; print('SHARE: pin load %.0f, taken by the Ø8 seat %.0f (%.0f %%), by the ring end %.0f (%.0f %%); post dowel force %.0f N'%(P,-fh,-100*fh/P,P+fh,100*(P+fh)/P,np.hypot(*fc_.sum(0)[:2]))); print('PIN: tangential %.1f um at planet centre, of which carrier wind-up on its dowels %.1f um; slope %.2f mrad = %.1f um over 10.5 mm face; own stiffness %.0f N/um'%(cf[0]*1e3,wj*19.5e3,cf[1]*1e3,cf[1]*10.5e3,P/((cf[0]-wj*19.5)*1e3)))
row=np.c_[m.nid,SS][usedn]; res=post(a.job,a.T,a.Kg,arr=dict(STRESS=row,DISP=np.c_[m.nid,u][usedn]))
if a.ccx:
    a.max=0; write(a.job,act_old); ok=ccx(a.job); print('--- CalculiX, same mesh and same closed set'); post(a.job,a.T,a.Kg)
if a.plastic:
    import plast
    Kt=3e7*(Gt.T@Gt) if tie else 0*K; Kt=Kt+__import__('scipy.sparse',fromlist=['x']).eye(nd,format='csr')*.002; st=[float(v) for v in a.steps.split(',')]
    o,P_,v_,ac=plast.run(xs,con,EL,'car',Tm,F,G,g0,act,3e6,Kt,st,first=v,Fp=Fpre)
    for lf,uu,pe_ in o:
        cf=np.linalg.lstsq(A_,uu[ps,1],rcond=None)[0]; wj=np.mean((xs[cj,0]*uu[cj,1]-xs[cj,1]*uu[cj,0])/625.); print('  lf %.2f: pin %.1f um over carrier, tilt %.1f um/10.5 mm, plastic strain max %.4f'%(lf,(cf[0]-wj*19.5)*1e3,cf[1]*10.5e3,pe_))
    i=np.unravel_index(P_.p.argmax(),P_.p.shape); print('  worst point near',xs[con['car'][i[1]][:4]].mean(0).round(2))
    CN=xs[con['car'][:,:4]].mean(1); pm=P_.p.max(0); rh_=np.hypot(CN[:,0]-19.5,CN[:,1]); rs_=np.hypot(CN[:,0]-RD/2**.5,np.abs(CN[:,1])-RD/2**.5); rq_=np.hypot(CN[:,0]-PC[0],CN[:,1]-PC[1])
    for lab,k in(('pin seat',(rh_<5.5)&(CN[:,2]>55.8)),('shank dowel holes',(rs_<4.5)&(CN[:,2]>58.5)),('posts',CN[:,2]<56)): print('  final plastic strain, %s: %.4f'%(lab,pm[k].max()))
    np.savez('run/%s_pl.npz'%a.job,us=np.array([x[1] for x in o]),lf=[x[0] for x in o],p=P_.p)
