import sys; sys.path.insert(0,'/home/claude/calc-3253'); import os; os.chdir('/home/claude/calc-3253')
import numpy as np, pickle; from math import *; from heat import loss
R=pickle.load(open('sens.pkl','rb')); O=R[-1]; N=(1+79/17)*(1+75/17)
# winding: round Ø0.85 grade 1 (OD 0.909, 0.03012 ohm/m, LWW table of IEC 60317-0-1), 11 turns = 6+5 staggered, 2 parallel paths of 4 coils
off=(6*.6045+5*1.391)/11; mlt=(2*17.6+2*3.8+2*pi*off)*1.03e-3; path=4*11*mlt+.16; Rph=path*.03012/2; Lw=24*11*mlt
P1old=O[4]; Pold=lambda NI,T:P1old*NI**2*(1+.00393*(T-20))/(1+.00393*80)
Pnew=lambda I,T:3*I**2*Rph*(1+.00393*(T-20)); I=lambda NI:NI/5.5/sqrt(2)
kf=Pnew(I(504),100)/Pold(504,100); print('MLT %.1f mm, R20 %.1f mΩ, R100 %.1f mΩ, copper %.1f g, loss factor vs old %.3f, P(140,100°C) %.0f W, fill of slot %.3f, J %.0f A/mm2'%(mlt*1e3,Rph*1e3,Rph*1.3144e3,Lw*.5675e-6*8.96e6,kf,Pnew(I(504),100),11*.5675/O[6],I(504)/2/.5675))
A=48*6.1e-3*17e-3; Cu=Lw*.5675e-6*8960*390
sc={'好：真空灌封，贴齿':(.33,4.2),'中':(.60,3.),'差：浸漆有气隙':(1.1,1.2)}
def sim(T,wo,T0,Rws,Cx,k3=1.,Tlim=155.,leg=None,tmax=3000,Ta=25.,Pinv=0,dt=.02):
    NI,_,pf,_,_=loss(O,N,T,wo); i=I(NI)*k3; Tw=Ts=Th=T0; Cw=Cu+Cx; Cs=83.; Ch=.21*900+.45*460; Rsh=.083*1.5; Rh=2.47 if leg is None else 1/(1/2.47+1/(leg+.43)); t=0
    while t<tmax:
        P=Pnew(i,Tw); q=(Tw-Ts)/Rws; q2=(Ts-Th)/Rsh; Tw+=dt*(P-q)/Cw; Ts+=dt*(pf+q-q2)/Cs; Th+=dt*(q2+Pinv+T*wo*.075-(Th-Ta)/Rh)/Ch; t+=dt
        if Tw>=Tlim: return t
    return inf
for T in(140,120,100):
    for T0 in(25,40,60):
        print(T,'N·m from',T0,{n:[round(sim(T,.5,T0,r,c,k),1) for k in(1.,1.05)] for n,(r,c) in sc.items()})
# steady state
def steady(leg,Rws,lim,which):
    lo,hi=0,140
    for _ in range(40):
        T=(lo+hi)/2; NI,_,pf,_,_=loss(O,N,T,3); i=I(NI); Rh=2.47 if leg is None else 1/(1/2.47+1/(leg+.43)); Tw=80
        for _ in range(60):
            P=Pnew(i,min(Tw,400)); Pi=np.interp(i,[0,25,28,65],[3,10.3,11.9,43.9]); Th=25+Rh*(P+pf+Pi+T*3*.075); Ts=Th+.125*(P+pf); Tw=Ts+Rws*P
        v=Th if which=='h' else Tw; lo,hi=(T,hi) if v<lim else (lo,T)
    return lo
for leg in(None,1.,.5): print('continuous leg',leg,'housing 65:',[round(steady(leg,r,65,'h'),1) for r in(.33,1.1)],'winding 155:',[round(steady(leg,r,155,'w'),1) for r in(.33,1.1)])
# G1 comparison
PTS=((140,.5),(60,2),(45,3),(30,6),(20,12),(10,18)); pre=lambda r,n:np.array([[loss(r,n,T,w,kfe=1.)[1],loss(r,n,T,w,kfe=1.)[2]] for T,w in PTS])
o=pre(O,N); B=[pre(r,22.5) for r in R[:-1]]; b0=B[0]; k=1.7
f=lambda go,gg,b,k:100*(1-(o[:,0]*go+k*o[:,1])/(b[:,0]*gg+k*b[:,1]))
print('W ours',(o[:,0]*kf+k*o[:,1]).round(1),'G1 same wire practice',(b0[:,0]*kf+k*b0[:,1]).round(1),'G1 fill .45',(b0[:,0]+k*b0[:,1]).round(1))
print('equal practice',f(kf,kf,b0,k).round()); print('G1 slot fill 0.45 no leads',f(kf,1.,b0,k).round())
rng=np.random.default_rng(2); S=np.array([f(kf*rng.uniform(.97,1.05),1.07*.45/rng.uniform(.36,.50),B[rng.integers(len(B))],rng.uniform(1.3,2.2)) for _ in range(20000)])
print(PTS); [print('P%d'%p,np.percentile(S,p,axis=0).round()) for p in(5,50,95)]; print('>=40%',(S>=40).mean(0).round(2))
# FET junction with pads
print('FET rise over cover: 65 A %.0f K, 28 A %.0f K'%((43.9-3.2)/6*(5.3+.8),(11.9-.6)/6*6.1))
