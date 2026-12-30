import math as m
pi=m.pi
print('--- gears stage 2 (m0.8, 17/31/79, a=19.5)'); T=140.; 
Ts=T/(1+79/17); Tr=T-Ts; print('sun T %.2f  ring T %.2f'%(Ts,Tr))
aw=m.acos(.8*48/2*m.cos(m.radians(20))/19.5); print('working pressure angle %.2f deg'%m.degrees(aw))
rws=19.5*17/48; Ft=Ts*1e3/4/rws; Fn=Ft/m.cos(aw); Fp=T*1e3/4/19.5; print('Ft/planet %.0f N  Fn %.0f  pin force %.0f N (K=1, 140 Nm)'%(Ft,Fn,Fp))
# contact ratio sun-planet
rb1=.8*17/2*m.cos(m.radians(20)); rb2=.8*31/2*m.cos(m.radians(20)); ra1=15.77/2; ra2=26.33/2
pb=pi*.8*m.cos(m.radians(20)); ea=(m.sqrt(ra1**2-rb1**2)+m.sqrt(ra2**2-rb2**2)-19.5*m.sin(aw))/pb; print('contact ratio sun/planet %.3f'%ea)
def hertz(F,b,R1,R2,E=206000.,nu=.3):
    Es=E/(2*(1-nu**2)); R=1/(1/R1+1/R2); return m.sqrt(F*Es/(pi*b*R))
r1=rb1*m.tan(aw); r2=rb2*m.tan(aw); s=hertz(Fn,11,r1,r2); print('sun/planet Hertz at pitch point K=1: %.0f MPa'%s)
for n,K in [('140 x Kg1.25 x KHb1.3 xKv1.05',1.25*1.3*1.05),('280 same',2*1.25*1.3*1.05),('40 walking',40/140*1.25*1.3*1.05),('140, tilted mesh KHb 2.5',1.25*2.5*1.05)]: print('   %-32s sH %.0f  vs sHlim 1500 -> SH %.2f'%(n,s*m.sqrt(K),1500/(s*m.sqrt(K))))
rr=.8*79/2*m.cos(m.radians(20))*m.tan(aw); s=m.sqrt(Fn*(206000/(2*.91))/(pi*11)*(1/r2-1/rr)); print('planet/ring Hertz K=1 %.0f MPa'%s)
print('--- planet pin 2: free torque -> support ring carries no torque, pin is a cantilever from the Ø8 neck')
arm=55.85-50.1; Z=pi/32*(8**4-4**4)/8; A=pi/4*(64-16)
for n,K in [('140',1),('140 Kg1.25',1.25),('280',2),('280 Kg1.25',2.5)]:
    F=Fp*K; M=F*arm; L=63.9-56.75; e=arm+(56.75-55.85)+L/2; p=F/(8*L)*(1+6*e/L)
    print('  %-10s F=%.0f M=%.1f Nm neck bending %.0f MPa (x Kt1.6=%.0f) shear %.0f; socket edge pressure w/o shoulder %.0f MPa'%(n,F,M/1e3,M/Z,1.6*M/Z,2*F/A,p))
print('--- stage 1 pins Ø4'); F1=Ts*1e3/4/11.7; a1=33.95-30.3; L=2.65; 
for K in (1,1.25,2,2.5): 
    F=F1*K; print('  K=%.2f F=%.0f bending %.0f MPa socket edge %.0f MPa'%(K,F,F*a1/(pi*64/32),F/(4*L)*(1+6*(a1+L/2)/L)))
print('--- pin press Ø8 p6/P7, 7075, thick-cyl')
Ea,Es,na,ns=71700.,210000.,.33,.3
for d in (24,36,48):
  for co in (5.5/4,9.25/4):
    c=co; H=(c*c+1)/(c*c-1); ci=2; Hi=(ci*ci+1)/(ci*ci-1)
    p=(d/1000/8)/((H+na)/Ea+(Hi-ns)/Es); print('  interference %d um, Do/Di %.2f: p=%.0f hoop=%.0f vMises~%.0f MPa'%(d,co,p,p*H,p*m.sqrt(H*H+H+1)))
print('--- output bearing RA5008C C=5.10 C0=7.19 dp=57')
for n,Fr,M,Fa in [('landing 1000N+60+45Nm+150N',1000,105+1000*.0056,150),('landing without sideways',1000,60+5.6,0),('shank 0.3m sideways only',150,45,150),('walking 500N+30+22',500,52+2.8,75)]:
    P0=Fr+2*M*1e3/57+.44*Fa; P=Fr+2*M*1e3/57+.45*Fa; print('  %-28s P0=%.0f fs=%.2f  L10(fw1.2)=%.1f Mrev'%(n,P0,7190/P0,(5100/(1.2*P))**(10/3)))
def fm(T,d,P,d2,dk,mu,csk=False): return T*1e3/(.159*P+.577*d2*mu+dk/2*mu/(m.sin(m.radians(45)) if csk else 1))
print('--- preload'); f25=fm(1.2,2.5,.45,2.208,3.6,.12); f2=fm(.31,2,.4,1.74,3.1,.12,True); f25c=fm(.63,2.5,.45,2.208,3.8,.12,True)
print('  M2.5 12.9 1.2Nm: %.0f N (%.0f MPa on 3.39); mu.16 %.0f, mu.09 %.0f'%(f25,f25/3.39,fm(1.2,2.5,.45,2.208,3.6,.16),fm(1.2,2.5,.45,2.208,3.6,.09)))
print('  M2 8.8 csk .31Nm: %.0f N (%.0f MPa on 2.07)'%(f2,f2/2.07)); print('  M2.5 8.8 csk .63Nm: %.0f N'%f25c)
print('--- clamp ring / inner ring separation'); 
W=8*f2
for lev in (1.0,.49): print('  lever %.2f: ring clamp %.0f N, opens at M=%.0f Nm (R=26)'%(lev,W*lev,W*lev*26/2/1e3))
for M in (55,66,111): print('  M=%d Nm: outer-bolt pull 4M/(nD)=%.0f N (M2 8.8 yield 640*2.07=%.0f)'%(M,4*M*1e3/(8*46.9),640*2.07))
print('--- slip of joints')
for n,nb,F,r,TT in [('shank 8xM4 8.8 (F=4.05kN)',8,4050,17,140),('shank 8xM4 12.9 (F=6.9kN)',8,6900,17,140),('thigh 8xM4 8.8',8,4050,36.5,140),('front 8xM2.5',8,f25,36.8,Ts),('ring1 6xM2.5',6,f25c,23.5,Ts*75/92)]:
    print('  %-28s hold mu.10/.15 = %.0f/%.0f Nm vs %.0f (shock %.0f)'%(n,nb*F*.1*r/1e3,nb*F*.15*r/1e3,TT,2*TT))
print('--- dowels alone')
for n,nb,d,L,r,TT,cap in [('shank 4xØ5',4,5,7,12,140,15500),('thigh 4xØ4',4,4,5,36.5,140,11000),('ring2 8xØ3',8,3,11.5,34.6,Tr,6500),('ring1 4xØ2',4,2,2,23.5,Ts*75/92,2750)]:
    for K in (1,2): F=K*TT*1e3/r/nb; print('  %-11s K%d F=%.0f N bearing %.0f MPa shear use %.2f; if only half the pins bear: %.0f MPa'%(n,K,F,F/(d*L*(.5 if 'ring2' in n else 1)),F/cap,2*F/(d*L*(.5 if 'ring2' in n else 1))))
print('--- fall 5kN at rear rim, moment at front joint'); M=5*41.4; print('  %.0f Nm -> %.0f N per M2.5 vs preload %.0f'%(M,4*M*1e3/(8*73.6),f25))
print('--- lip of RA5008 seat'); q=111e3/(pi*31.75**2); print('  111 Nm: %.1f N/mm, bending %.0f MPa nominal'%(q,6*q*1.25/1.6**2))
print('--- thermal'); 
for dT in (40,60,80): print('  +%dK: Ø66 seat opens %.0f um, Ø69.2 %.0f, Ø50 journal grows %.0f, axial stack loses %.0f um'%(dT,66*12.1e-3*dT,69.2*12.1e-3*dT,50*12.1e-3*dT,20*12.1e-3*dT))
print('--- crossed roller stiffness (Palmgren line contact, assumed 48 rollers Ø3 x 2.7 eff)')
import numpy as np
n=24; R=28.5; ph=np.linspace(0,2*pi,n,endpoint=False)
def mom(th):
    d=th*R*np.cos(ph)*.7071; M=0
    for s in (1,-1): 
        x=np.clip(s*d,0,None)/2; Q=(x/(3.84e-5)*2.7**.8)**(1/.9); M+=(Q*.7071*R*abs(np.cos(ph))).sum()
    return M/1e3
for M in (55,66,111):
    lo,hi=0,.05
    for _ in range(60): 
        t=(lo+hi)/2; lo,hi=(t,hi) if mom(t)<M else (lo,t)
    print('  %d Nm -> %.2f mrad (rollers only); over 11 mm face %.0f um; at 6706 plane 22 mm: %.0f um'%(M,t*1e3,t*11e3,t*22e3))
