"""Stage 2 load distribution: 4 planets, floating sun, pin/tooth/needle errors, helix misalignment with lead crown. Monte Carlo over tolerances."""
import numpy as np; from math import *
rng=np.random.default_rng(3); AL=radians(20)
i2=79/17+1; rs=6.8; c=16.0 # mesh stiffness N/(mm um) (ISO 6336-1 order of magnitude, assumed)
aw=acos(48*.4*cos(AL)/19.5)
def run(T,b,tp,n=1500,kpin=420.,tol_t=5.,cl=4.,fh=(8.,7.),crown=6.,ringflex=None,ns=41):
    """T N·m out; b mm; tp pin true position dia (um); tol_t tooth thickness +-um; cl needle clearance spread; fh helix slope tolerances sun/planet (um over b)"""
    Ft=T*1e3/i2/rs/4; out=[]; km=c*b; ks=1/(2/km/ (4)+1/kpin) if ringflex is None else 1/(2/km/4+1/kpin+1/ringflex)  # N of pin force per um pin tangential error
    x=np.linspace(-.5,.5,ns)
    for _ in range(n):
        r=tp/2*np.sqrt(rng.random(4)); a=rng.random(4)*2*pi; e=r*np.cos(a)+rng.normal(0,tol_t/3,4)*sqrt(2)/1.0*.5+rng.uniform(-cl/2,cl/2,4)
        m=(e[0]-e[1]+e[2]-e[3])/4   # only mode the floating sun cannot equalise
        F=2*Ft+np.array([1,-1,1,-1])*ks*m
        if F.min()<0: F=np.where(F<0,0,F); F*=8*Ft/F.sum()
        f=F.max()/2
        g=hypot(rng.normal(0,fh[0]/3),rng.normal(0,fh[1]/3)); g=min(g,12)  # misalignment um over b
        gap=g*(x+.5)+crown*4*x**2; gap-=gap.min(); lo,hi=0,2000.
        for _ in range(50):
            d=(lo+hi)/2; w=c*np.maximum(d-gap,0); 
            if w.mean()*b>f/cos(aw): hi=d
            else: lo=d
        out.append((F.max()/(2*Ft),w.max()/(f/cos(aw)/b)))
    return Ft,np.array(out)
from importlib import util; import sys; sys.path.insert(0,'..')
from gfin import *
def sH0(b,Ft): # contact stress at K=1
    S=stage(.8,17,31,79,b,19.5,.4,4,140/i2,Kg=1.); base=S['sH']/sqrt(1.25*1.05)*sqrt(Ft/S['Ft']); return base,S['sF1']/(1.25*1.05)*Ft/S['Ft'],S['sF2']/(1.25*1.05)*Ft/S['Ft']
def rep(name,b,tp,crown=6,**k):
    print(name)
    for T,NL in((280,1e3),(140,1e5),(50,5e7)):
        Ft,o=run(T,b,tp,crown=crown,**k); K=o[:,0]*o[:,1]*1.05; s0,f1,f2=sH0(b,Ft); q=np.percentile(K,[50,95]); z=ZNT(NL)*(1 if NL<=1e5 else .92)
        print(f'  {T:4d} N·m NL {NL:.0e}: Kγ {np.percentile(o[:,0],50):.2f}/{np.percentile(o[:,0],95):.2f}  KHβ {np.percentile(o[:,1],50):.2f}/{np.percentile(o[:,1],95):.2f}  SH(MQ) {1500*z/(s0*sqrt(q[0])):.2f}/{1500*z/(s0*sqrt(q[1])):.2f}  SF planet {700*YNT(NL)/(f2*q[0]):.2f}/{700*YNT(NL)/(f2*q[1]):.2f}')
if __name__=='__main__':
    rep('as drawn b 10.5, pins Ø0.015, crown 6',10.5,15.)
    rep('b 10.5, pins Ø0.030',10.5,30.)
    rep('b 10.5, pins Ø0.008, matched planets',10.5,8.,tol_t=2.,cl=2.)
    rep('b 11.5, pins Ø0.008, matched',11.5,8.,tol_t=2.,cl=2.)
    rep('b 12.5, pins Ø0.008, matched',12.5,8.,tol_t=2.,cl=2.)
    rep('b 10.5, Ø0.008, matched, helix 5/5 (sun ground)',10.5,8.,tol_t=2.,cl=2.,fh=(5.,5.),crown=4)
