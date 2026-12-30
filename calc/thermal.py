"""Lumped network: winding - stator iron - housing - ambient (+ board on the cover). Estimated parameters flagged in the report."""
import numpy as np
from math import *
import pickle; from heat import loss
R_=pickle.load(open('heat.pkl','rb')); O=R_[0]; N=(1+79/17)*(1+75/17)
Cw=.082*385+12; Cs=.180*460; Ch=.21*900+.45*460   # copper+varnish; stator; housing Al + thermally tied steel
A_slot=24*2*6.5e-3*17e-3+24*3.5e-3*17e-3; Rws=(0.25e-3/.2+1/2500)/A_slot   # liner 0.25 mm k=.2 + slot fill/contact
Rsh=1/(3000*pi*.075*.017); Ao=pi*.08*.067*1.25+2*pi*.04**2
def Rha(leg): return 1/(1/(1/(13*Ao))+ (1/leg if leg else 0))
def run(To,wo,Ta=25.,T0=None,leg=None,tmax=20000,Tlim=155.,Tinv=2.,dt=.05,hold=True):
    Tw=Ts=Th=T0 if T0 is not None else Ta; t=0; Rh=Rha(leg)
    ni,pc,pf,_,_=loss(O,N,To,wo); pmech=max(0,To*wo*(1/.93-1))
    while t<tmax:
        h=dt if t<120 else .5
        P=pc*(1+.00393*(Tw-20))/(1+.00393*80); q1=(Tw-Ts)/Rws; q2=(Ts-Th)/Rsh; q3=(Th-Ta)/Rh
        Tw+=h*(P-q1)/Cw; Ts+=h*(pf+q1-q2)/Cs; dTh=h*(q2+Tinv+pmech-q3)/Ch; Th+=dTh; t+=h
        if Tw>=Tlim: return t,Tw,Ts,Th
        if t>200 and abs(dTh/h)<2e-5: break
    return inf,Tw,Ts,Th
if __name__=='__main__':
    print('Rws %.3f Rsh %.3f free-air Rha %.2f, Cw %.0f Cs %.0f Ch %.0f'%(Rws,Rsh,Rha(None),Cw,Cs,Ch))
    from sys import argv
    Pinv=lambda ni:float(np.interp(ni/5.5/sqrt(2),[0,25,28,65],[3.,10.3,11.9,43.9]))  # board agent's loss model
    for T0 in(25,40,60,80):
        print('hold 140 N·m from %d°C: %.1f s'%(T0,run(140,.5,T0=T0,Tinv=Pinv(504))[0]),' 120: %.1f s  100: %.1f s'%(run(120,.5,T0=T0,Tinv=Pinv(420))[0],run(100,.5,T0=T0,Tinv=Pinv(341))[0]))
    for leg in(None,1.0,.5):
        for lim,name in((155,'winding155'),(None,'housing65')):
            lo,hi=0,140
            for _ in range(18):
                M=(lo+hi)/2; r=run(M,3,leg=leg,Tinv=Pinv(loss(O,N,M,3)[0]),Tlim=155,dt=.1); ok=(r[0]==inf) and (True if lim else r[3]<65)
                lo,hi=(M,hi) if ok else (lo,M)
            r=run(lo,3,leg=leg,Tinv=Pinv(loss(O,N,lo,3)[0]),Tlim=400); print('leg',leg,name,'continuous %.1f N·m at 3 rad/s: Tw %.0f Th %.0f'%(lo,r[1],r[3]))
