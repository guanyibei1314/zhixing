import sys; sys.path.insert(0,'/home/claude/calc-3253')
import numpy as np; from math import *; from share import run,sH0; from gfin import YNT
H=log(1.6)/log(500)
def ZN(N): return 1.6 if N<=1e5 else (1.6*(1e5/N)**H if N<5e7 else (5e7/N)**(-log(.92)/log(1e10/5e7)))
def life(x5e7): # contacts at which SH*... = 1, x = SH at ZNT=1 (incl. .92 lubricant factor)
    if x5e7<1: return 5e7*x5e7**(1/H) if x5e7*1.6>=1 else 0
    return min(1e10,5e7*x5e7**(log(1e10/5e7)/-log(.92)))
CP=3.; b=10.5
KH={280:(1.65,1.99),140:(1.5,1.99),50:(1.7,1.99)}; NL={280:1e3,140:1e5,50:5e7}
def rep(nm,b=10.5,lim=1500.,tp=8.,t=2.,cl=2.,kpin=150.,KH=KH,shock=280):
    print(nm)
    for T in(shock,140,50):
        n=NL.get(T,1e3); Ft,o=run(T,b,tp,n=6000,kpin=kpin,tol_t=t,cl=cl,ns=5); g=np.percentile(o[:,0],[50,95]); s0,f1,f2=sH0(b,Ft); kh=KH.get(T,KH[280]); r=[]
        for kg,kb in((g[0],kh[0]),(g[1],kh[0]),(g[1],kh[1])):
            K=kg*kb*1.05; x1=lim*(1. if n<=1e5 else .92)/(s0*sqrt(K)); SH=x1*ZN(n); KF=kg*1.05*kb**.83; L=life(lim*.92/(s0*sqrt(K)))
            r.append((round(kg,2),kb,'SH %.2f'%SH,'SF sun %.2f planet %.2f'%(700*YNT(n)/(f1*KF),700*YNT(n)/(f2*KF)),'N(SH=1) %.1e = %.0f h@1Hz, %.0f events; N(SH=1.2) %.1e'%(L,L/CP/3600,L/CP,life(lim*.92/(s0*sqrt(K))/1.2)),
              'ring2 root %.0f MPa SF 31CrMoV9 %.2f 42CrMo4 %.2f'%(225*T/140*KF,*(2*s*.7*(1.6 if n<=1e3 else max(1,1.6*(1e3/n)**(log(1.6)/log(3000))))/(225*T/140*KF) for s in(420,363)))))
        for q in r: print('  ',T,*q)
if __name__=='__main__':
    rep('built, FIX C tolerances'); rep('built, pins 0.015, unsorted',tp=15.,t=5.,cl=4.)
    rep('ME grade 1650',lim=1650.); rep('width 11.5',b=11.5); rep('width 13',b=13.); rep('shock limited to 210',shock=210)
