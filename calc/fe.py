import os
os.environ.setdefault("OMP_NUM_THREADS","1")
"""2D nonlinear magnetostatics (P1 triangles, Newton) on gmsh meshes. Full cross-section."""
import gmsh, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from math import *
mu0=4e-7*pi
# BH curve: 0.2 mm non-oriented steel, typical (see report); H A/m, B T
_H=[0,20,30,50,70,100,150,200,400,800,1500,2500,5000,7500,10000,20000,50000,100000,300000,1200000]
_J=[0,.076,.19,.59,.84,1.04,1.19,1.26,1.36,1.43,1.49,1.55,1.64,1.71,1.76,1.88,1.98,2.02,2.03,2.03] # Tata NO20-1200H datasheet to 20 kA/m; above: extrapolated to Js~2.03 T
BH=np.array([[h,j+mu0*h] for h,j in zip(_H,_J)])
_B2=np.linspace(0,3.2,3201)**2
from scipy.interpolate import PchipInterpolator
_h=PchipInterpolator(BH[:,1],BH[:,0]); _b=np.linspace(0,3.3,6601)
_nu=np.empty_like(_b); _nu[1:]=_h(_b[1:])/_b[1:]; _nu[0]=_nu[1]
_b2=_b**2; _dnu=np.gradient(_nu,_b2)
def nu_iron(b2): 
    b2=np.minimum(b2,3.29**2); return np.interp(b2,_b2,_nu),np.interp(b2,_b2,_dnu)
def sector(o,r1,r2,a1,a2):
    p=[o.addPoint(r*cos(a),r*sin(a),0) for r,a in((r1,a1),(r2,a1),(r2,a2),(r1,a2))]; c=o.addPoint(0,0,0)
    l=[o.addLine(p[0],p[1]),o.addCircleArc(p[1],c,p[2]),o.addLine(p[2],p[3]),o.addCircleArc(p[3],c,p[0])]
    return o.addPlaneSurface([o.addCurveLoop(l)])
def ring(o,r1,r2):
    a=o.addDisk(0,0,0,r2,r2); 
    if r1<=0:return a
    b=o.addDisk(0,0,0,r1,r1); return o.cut([(2,a)],[(2,b)])[0][0][1]
class Motor:
    def __init__(s,**k):
        s.__dict__.update(dict(Ns=24,p=10,Rso=37.5,Rsi=28.2,Rm=27.5,hm=2.6,Rri=22.5,alpha=.86,wt=4.0,hy=2.4,bo=1.6,ht=.9,L=18.,Br=1.25,mur=1.05,parallel=True,h=1.),**k) if False else s.__dict__.update({**dict(Ns=24,p=10,Rso=37.5,Rsi=28.2,Rm=27.5,hm=2.6,Rri=22.5,alpha=.86,wt=4.0,hy=2.4,bo=1.6,ht=.9,L=18.,Br=1.25,mur=1.05,h=1.),**k})
    def mesh(s,th=0.):
        g=gmsh; g.initialize(); g.option.setNumber("General.Terminal",0); g.model.add("m"); o=g.model.occ
        Rg=[s.Rm+(s.Rsi-s.Rm)*x for x in(1/3,2/3)]
        surf=[(2,ring(o,s.Rri,s.Rm-s.hm)),(2,ring(o,s.Rm-s.hm,s.Rm)),(2,ring(o,s.Rm,Rg[0])),(2,ring(o,Rg[0],Rg[1])),(2,ring(o,Rg[1],s.Rsi)),(2,ring(o,s.Rsi,s.Rso))]
        tp=pi/s.p
        tools=[(2,sector(o,s.Rm-s.hm,s.Rm,th+k*tp-s.alpha*tp/2,th+k*tp+s.alpha*tp/2)) for k in range(2*s.p)]
        ts=2*pi/s.Ns; Ry=s.Rso-s.hy; Rt=s.Rsi+s.ht; Rt2=s.Rsi+s.ht+.6
        def pt(r,a): return o.addPoint(r*cos(a),r*sin(a),0)
        def onside(r,sg,k): # point at radius r on tooth k flank
            return k*ts+sg*asin(s.wt/2/r)
        for k in range(s.Ns): # slot between tooth k and k+1
            mid=(k+.5)*ts; ab=s.bo/2/s.Rsi
            for sg in(0,1):
                if sg==0: a0=mid-ab; f=lambda r:onside(r,1,k)
                else: a0=mid+ab; f=lambda r:onside(r,-1,k+1)
                c=o.addPoint(0,0,0)
                P=[pt(Rt,mid),pt(Rt,a0),pt(Rt2,f(Rt2)),pt(Ry,f(Ry)),pt(Ry,mid)]
                l=[o.addLine(P[0],P[1]),o.addLine(P[1],P[2]),o.addLine(P[2],P[3])]
                l.append(o.addCircleArc(P[3],c,P[4]) ); l.append(o.addLine(P[4],P[0]))
                tools.append((2,o.addPlaneSurface([o.addCurveLoop(l)])))
            tools.append((2,sector(o,s.Rsi,Rt,mid-ab,mid+ab)))
        o.fragment(surf,tools); o.removeAllDuplicates(); o.synchronize()
        # sizes via field on radius
        f=g.model.mesh.field; m=f.add("MathEval")
        rg=(s.Rm+s.Rsi)/2; e=(s.Rsi-s.Rm)/2.4
        f.setString(m,"F",f"{e}+0.13*Max(0,Fabs(Sqrt(x*x+y*y)-{rg})-{(s.Rsi-s.Rm)/2})*{s.h}")
        f.setAsBackgroundMesh(m); g.option.setNumber("Mesh.MeshSizeExtendFromBoundary",0); g.option.setNumber("Mesh.MeshSizeFromPoints",0); g.option.setNumber("Mesh.MeshSizeMax",1.3)
        g.model.mesh.generate(2)
        nt,xy,_=g.model.mesh.getNodes(); mp=np.zeros(int(nt.max())+1,int); mp[nt]=np.arange(len(nt)); xy=xy.reshape(-1,3)[:,:2]
        _,_,en=g.model.mesh.getElements(2); T=mp[en[0].reshape(-1,3)]; g.finalize()
        used=np.unique(T); r=-np.ones(len(xy),int); r[used]=np.arange(len(used)); s.xy=xy[used]; s.T=r[T]
        s.th=th; s._classify(Rg)
    def _classify(s,Rg):
        x=s.xy[s.T]; c=x.mean(1); s.c=c; R=np.hypot(*c.T); A=np.arctan2(c[:,1],c[:,0]); n=len(R)
        d1=x[:,1]-x[:,0]; d2=x[:,2]-x[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]
        neg=det<0; s.T[neg]=s.T[neg][:,[0,2,1]]; x=s.xy[s.T]; s.area=abs(det)/2
        b=np.stack([x[:,1,1]-x[:,2,1],x[:,2,1]-x[:,0,1],x[:,0,1]-x[:,1,1]],1); c_=np.stack([x[:,2,0]-x[:,1,0],x[:,0,0]-x[:,2,0],x[:,1,0]-x[:,0,0]],1)
        s.gx=b/(2*s.area[:,None]); s.gy=c_/(2*s.area[:,None])
        s.reg=np.zeros(n,int) # 0 air 1 rotor iron 2 magnet 3 stator iron 4 copper
        s.reg[R<s.Rm-s.hm]=1
        tp=pi/s.p; k=np.round((A-s.th)/tp); off=A-s.th-k*tp
        mag=(R>s.Rm-s.hm)&(R<s.Rm)&(abs(off)<s.alpha*tp/2); s.reg[mag]=2
        s.Mx=np.zeros(n); s.My=np.zeros(n); sg=np.where(k.astype(int)%2==0,1,-1); ac=s.th+k*tp
        s.Mx[mag]=(sg*np.cos(ac))[mag]*s.Br/mu0/s.mur; s.My[mag]=(sg*np.sin(ac))[mag]*s.Br/mu0/s.mur
        s.gap=(R>Rg[0])&(R<Rg[1]); s.Rg=Rg; s.Rel=R; s.Ael=A
        ts=2*pi/s.Ns; st=R>s.Rsi; kk=np.floor(A/ts).astype(int); mid=(kk+.5)*ts; half=(A>mid).astype(int)
        Rt=s.Rsi+s.ht; Ry=s.Rso-s.hy
        s.reg[st]=3
        op=st&(R<Rt)&(abs(A-mid)*s.Rsi<s.bo/2); s.reg[op]=0
        a1=kk*ts; tw=lambda da:R*np.sin(da)
        inflank=np.where(half==0,tw(A-a1),tw((kk+1)*ts-A))>s.wt/2
        # sloped wedge line between (Rt,a0) and (Rt+.6,flank)
        ab=s.bo/2/s.Rsi; ar=np.arcsin(np.minimum(1,s.wt/2/(Rt+.6))); aa=np.where(half==0,A-a1,(kk+1)*ts-A)
        a0=ts/2-ab; 
        def P(r,a): return r*np.cos(a),r*np.sin(a)
        x0,y0=P(Rt,a0); x1,y1=P(Rt+.6,ar); px,py=P(R,aa); side=(x1-x0)*(py-y0)-(y1-y0)*(px-x0)
        sref=np.sign((x1-x0)*(P(Ry,ts/2)[1]-y0)-(y1-y0)*(P(Ry,ts/2)[0]-x0))
        cu=st&(R<Ry)&(R*np.cos(ts/2-aa)>Rt*np.cos(ab)*.9995-0.02)&inflank&(side*sref>0)&(~op); s.reg[cu]=4
        s.slot=np.where(cu,kk%s.Ns,-1); s.half=half
        # winding: tooth k angle
        s.jA=np.zeros((3,n))
        e=[(k*s.p*2*pi/s.Ns)%(2*pi) for k in range(s.Ns)]
        s.phase=[]
        for a in e:
            q=int(((a+pi/6)%(2*pi))//(pi/3)); s.phase.append([(0,1),(2,-1),(1,1),(0,-1),(2,1),(1,-1)][q])
        for sl_ in range(s.Ns):
            for h in(0,1):
                t=sl_ if h==0 else (sl_+1)%s.Ns; ph,sgn=s.phase[t]; m=cu&(s.slot==sl_)&(half==h)
                s.jA[ph,m]+=sgn*(1 if h==0 else -1)
        s.Ahalf=s.area[cu].sum()/(2*s.Ns)
        s.bnd=np.where(np.hypot(*s.xy.T)>s.Rso-1e-6)[0]; s.bni=np.where(np.hypot(*s.xy.T)<s.Rri+1e-6)[0]
    def solve(s,NI=(0,0,0),pm=1.,A0=None,tol=1e-6):
        """NI: amp-turns per coil for phases abc (instantaneous). lengths in mm: A in T*mm"""
        n=len(s.xy); T=s.T; J=sum(NI[k]*s.jA[k] for k in range(3))/s.Ahalf  # A/mm2
        ar=s.area; F=np.zeros(n); fe=(J*ar/3)[:,None]*np.ones(3)*1e6*1e-3*1e-3*1e3 # scaled below
        # work in SI with mm grads: B[T]=dA/dx, A in T*mm ; nu*B [A/m]; curl eq: int nu grad.grad (per mm^2*mm2)= int J*1e3 [A/m per mm]
        fe=(J*1e3*ar/3)[:,None]*np.ones(3)
        fm=pm*(s.Mx[:,None]*s.gy-s.My[:,None]*s.gx)*ar[:,None]
        np.add.at(F,T,fe+fm)
        A=np.zeros(n) if A0 is None else A0.copy(); free=np.setdiff1d(np.arange(n),np.r_[s.bnd,s.bni])
        iron=(s.reg==1)|(s.reg==3); I=np.repeat(T,3,1).ravel(); Jx=np.tile(T,(1,3)).ravel()
        GG=s.gx[:,:,None]*s.gx[:,None,:]+s.gy[:,:,None]*s.gy[:,None,:]
        def state(A):
            Bx=(A[T]*s.gy).sum(1); By=-(A[T]*s.gx).sum(1); nu=np.full(len(T),1/mu0); nu[s.reg==2]/=s.mur; d=np.zeros(len(T)); b2=Bx**2+By**2
            nu[iron],d[iron]=nu_iron(b2[iron]); return Bx,By,nu,d
        def res(A,nu):
            Ae=A[T]; r=F.copy(); np.add.at(r,T,-(nu*ar)[:,None]*np.einsum('eij,ej->ei',GG,Ae)); return r[free]
        Bx,By,nu,d=state(A); r=res(A,nu); r0=np.linalg.norm(F[free])
        for it in range(40):
            gA=np.einsum('eij,ej->ei',GG,A[T])
            K=(nu*ar)[:,None,None]*GG+(2*d*ar)[:,None,None]*gA[:,:,None]*gA[:,None,:]
            K=sp.csr_matrix((K.ravel(),(I,Jx)),shape=(n,n))[free][:,free]
            dx=sl.splu(K.tocsc(),permc_spec='MMD_AT_PLUS_A',options=dict(SymmetricMode=True),diag_pivot_thresh=0.01).solve(r); w=1.; nr0=np.linalg.norm(r)
            while True:
                A1=A.copy(); A1[free]+=w*dx; Bx,By,nu,d=state(A1); r1=res(A1,nu)
                if np.linalg.norm(r1)<nr0*(1-.1*w) or w<.06: break
                w/=2
            A=A1; r=r1
            if np.linalg.norm(r)<tol*r0: break
        s.A=A; s.Bx=Bx; s.By=By; s.it=it
        # torque (Arkkio) N*m per mm length *L
        c=s.c[s.gap]; R=s.Rel[s.gap]; bx=Bx[s.gap]; by=By[s.gap]; br=(bx*c[:,0]+by*c[:,1])/R; bt=(-bx*c[:,1]+by*c[:,0])/R
        s.Tq=(R*br*bt*ar[s.gap]).sum()/(mu0*(s.Rg[1]-s.Rg[0]))*s.L*1e-9
        # flux linkage per series turn of a coil, summed over phase coils (Wb per turn/coil)
        Ae=A[T].mean(1); s.lam=np.array([(s.jA[k]*Ae*ar).sum()/s.Ahalf*s.L*1e-6 for k in range(3)])
        return s.Tq
    def dq(s,NIq,NId=0.,**kw):
        """currents aligned using the magnet-only linkage at this rotor position (peak amp-turns)"""
        if not hasattr(s,'_te') or s._te[0]!=s.th:
            s.solve(); l=s.lam; te=atan2((l[1]-l[2])/sqrt(3),(2*l[0]-l[1]-l[2])/3); s._te=(s.th,te,hypot((l[1]-l[2])/sqrt(3),(2*l[0]-l[1]-l[2])/3),s.A,s.Bx.copy(),s.By.copy())
        te=s._te[1]; ab=[NId*cos(te-k*2*pi/3)-NIq*sin(te-k*2*pi/3) for k in range(3)]
        return s.solve(ab,A0=s._te[3],**kw)

RHO20=1.724e-8
def copper(m,NIpk,fill=.45,Tc=100.,L=None):
    """total copper loss W for peak amp-turns per coil"""
    L=L or m.L; ts=2*pi/m.Ns; r=(m.Rsi+m.ht+m.Rso-m.hy)/2; wc=(r*ts-m.wt)/2
    mlt=2*L+2*(m.wt+pi*wc/2)+1.2; rho=RHO20*(1+.00393*(Tc-20))
    return m.Ns*rho*mlt*1e-3*(NIpk**2/2)/(fill*m.Ahalf*1e-6), mlt, wc
def torque(m,NI,NId=0.,pos=(0.,1/12.)):
    t=[]
    for x in pos:
        th=.003+x*2*pi/m.p/1.
        if getattr(m,'th',None)!=th or not hasattr(m,'xy'): m.mesh(th)
        t.append(m.dq(NI,NId))
    return float(np.mean(t))
