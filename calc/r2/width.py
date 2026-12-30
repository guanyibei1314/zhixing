"""Stage 2 at 10.5 / 12.5 / 13 / 13.5 mm usable face width, 6706 removed, outer shank support fitted.
KHb is scaled with a beam model of the pin (fitted to FEA's round 4 contact results) and FEA's own tooth-load model (khb.py)."""
import sys; sys.path[:0]=['/home/claude/calc-3253','/home/claude/calc-3253/r2']
import numpy as np; from math import *; from scipy.optimize import least_squares
import share; from share import run,sH0; from gfin import YNT; from s2final import ZN,life
E,G,F0=210e3,80e3,4128.
# Pin slope at 4128 N (mrad, mrad per mm load shift) from FEA's contact model with the rear end moved back (wfe/linw.py, mesh 0.7; 0.5 gives +2 % on the change).
# At zero stretch it returns FEA's own 2.76 mrad and 845 N; the slopes are scaled to FEA's converged 2.6.
# journal of the 6706 removed (--nj 1) in every case but the first; (usable width, slope, slope per mm, pin stiffness ratio)
q=2.6/2.76
SL={'A as built, 10.5':(10.5,2.6,-.42,1.),'B 10.5, journal gone, ring 2.2':(10.5,3.0*q,-.46*q,123/129),'C 10.5, ring 4.2':(10.5,2.12*q,-.36*q,155/129),'D 11.5, ring 3.2':(11.5,2.52*q,-.38*q,137/129),
 'E 12.5, ring 2.2':(12.5,3.14*q,-.42*q,116/129),'F 13.0, ring 2.2':(13.,3.18*q,-.413*q,115/129),'G 13.5, ring 2.2':(13.5,3.23*q,-.405*q,113/129)}
A0='A as built, 10.5'
if __name__=='__main__':
    def go(T,b,A0,A1,c=17.,crown=4.,co=0.,Kg=1.15):
        x=np.linspace(-b/2,b/2,801); dz=x[1]-x[0]; F=T*1e3/78*Kg; fr=F/F0; e=0.
        for _ in range(300):
            th=fr*(A0+A1*e)+co; g=lambda d:np.clip(d+th*x-crown*(2*x/b)**2,0,None)*c; lo,hi=-300,300
            for _ in range(50):
                d=(lo+hi)/2
                if g(d).sum()*dz<F/2: lo=d
                else: hi=d
            q=g(d); e+=.3*((q*x).sum()/q.sum()-e)
        return q.max()*b/(F/2),th*b,e
    base={50:1.68,140:1.59,280:1.72}; hib={50:1.99,140:1.99,280:1.99}; ktab={}; htab={}
    for k,(b,a0,a1,_) in SL.items():
        f=lambda k,T:np.mean([go(T,SL[k][0],*SL[k][1:3],co=.2+s*5/SL[k][0])[0] for s in(-1,1)]); g=lambda k,T:max(go(T,SL[k][0],*SL[k][1:3],c=c,crown=cr,co=.2+s*5/SL[k][0])[0] for s in(0,1) for c in(14,20) for cr in(0,4))
        ktab[k]={T:f(k,T)/f(A0,T) for T in(50,140,280)}; htab[k]={T:g(k,T)/g(A0,T) for T in(50,140,280)}
        print('%s: slope %.2f mrad, tilt over face at 50/140/280: %s um'%(k,a0,[float(round(go(T,b,a0,a1,co=.2)[1],1)) for T in(50,140,280)]))
    NL={280:1e3,140:1e5,50:5e7}
    for lim,g_ in((1500.,'MQ'),(1650.,'ME')):
        for k in SL:
            b=SL[k][0]
            for T in(280,210,140,50):
                share.rng=np.random.default_rng(3); n=NL.get(T,1e3); Ft,o=run(T,b,8.,n=6000,kpin=150.*SL[k][3],tol_t=2.,cl=2.,ns=5); g=np.percentile(o[:,0],[50,95]); s0,f1,f2=sH0(b,Ft); t=280 if T==210 else T; r=ktab[k][t]; sh=[];s1=[];s2=[];s3=[]
                for kg,kb in((g[0],base[t]*r),(g[1],base[t]*r),(g[1],hib[t]*htab[k][t])):
                    K=kg*kb*1.05; sh.append(lim*(1. if n<=1e5 else .92)/(s0*sqrt(K))*ZN(n)); KF=kg*1.05*kb**.83; s1.append(700*YNT(n)/(f1*KF)); s2.append(700*YNT(n)/(f2*KF)); s3.append(2*420*.7*(1.6 if n<=1e3 else max(1,1.6*(1e3/n)**(log(1.6)/log(3000))))/(225*10.5/b*T/140*KF))
                q=lambda v:' / '.join('%.2f'%i for i in v)
                print(g_,'%s T %d KHb %.2f(%.2f) | SH %s'%(k[:22],T,base[t]*r,hib[t]*htab[k][t],q(sh)),'' if g_=='ME' else '| sun %s | planet %s | ring2 %s'%(q(s1),q(s2),q(s3)))
