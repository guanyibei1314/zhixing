"""Final stage 2 rating, round 5 (FEA analysis.md section 11). KHb = FEA value + 0.06 for RA5008 tilt with the outer support (FEA: 0.04-0.08); high = 1.82 + 0.06. Ring 2 root 232 MPa at 140 N·m."""
import sys; sys.path[:0]=['/home/claude/calc-3253','/home/claude/calc-3253/r2']
import numpy as np, share; from math import *; from share import run,sH0; from gfin import YNT; from s2final import ZN,life
KH={50:1.71,140:1.48,210:1.50,280:1.56}; HI=1.88; NL={280:1e3,210:1e3,140:1e5,50:5e7}
YR=lambda n:1.6 if n<=1e3 else max(1,1.6*(1e3/n)**(log(1.6)/log(3000)))
def rate(nm,lim=1500.,tp=8.,t=2.,cl=2.):
    print(nm)
    for T,n in NL.items():
        share.rng=np.random.default_rng(3); Ft,o=run(T,10.5,tp,n=20000,kpin=180.,tol_t=t,cl=cl,ns=5); g=np.percentile(o[:,0],[50,95]); s0,f1,f2=sH0(10.5,Ft); r=[]
        for kg,kb in((g[0],KH[T]),(g[1],KH[T]),(g[1],HI)):
            z=1. if n<=1e5 else .92; x=lim/(s0*sqrt(kg*kb*1.05)); KF=kg*1.05*kb**.83
            r.append((x*z*ZN(n),700*YNT(n)/(f1*KF),700*YNT(n)/(f2*KF),1.4*420*YR(n)/(232*T/140*KF),1.4*420/(232*T/140*KF),life(.92*x),life(.92*x/1.2)))
        q=lambda i,f='%.2f':' / '.join(f%v[i] for v in r)
        print('  %3d N·m share %.2f/%.2f KHb %.2f(%.2f): SH %s | sun %s | planet %s | ring2 %s (no life credit %s) | contacts SH=1 %s, SH=1.2 %s'%(T,*g,KH[T],HI,q(0),q(1),q(2),q(3),q(4),q(5,'%.1e'),q(6,'%.1e')))
        if T==280: print('      SH=1 at',[round(280*v[0]**2) for v in r],'N·m')
rate('MQ, FIX C tolerances'); rate('MQ, pins 0.015, planets unsorted',tp=15.,t=5.,cl=4.); rate('ME steel, FIX C',lim=1650.)
print('FEA numbers rebuilt from my SUPERSEDED round 3 line (42CrMo4 1.42/1.50/2.6 x 420/363, root 199, KHb 1.12/1.23/1.56):')
for T,s,k0,k1 in((280,1.42,1.12,1.50),(140,1.50,1.23,1.42),(50,2.6,1.56,1.65)): print('  ',T,round(s*420/363*199/232*(k0/k1)**.83,2))
print('share in that old line: 1.42 at 140, 2.00 at 50 (misc.py)')
for T in(140,210,280): print('bond',T,round(229/(.86*T*79/96),2))
