import math as m, numpy as np, cadquery as cq
pi=m.pi; X='r4/exports/'
print('=== 1 ring-2 bond, ENG rule 25*0.6*0.5*0.7=5.25 N/mm2')
D=69.2; q=25*.6*.5*.7
for n,L,sub in (('ENG, full 12 mm',12,0),('land 5.8 only',5.8,0),('band 6.2 at D69.0, gap .1 rad, minus 8 slots',6.2,8*4.6*6.2)):
    A=pi*D*L-sub; print('  %-46s A %.0f mm2 T %.0f N·m  SF140 %.2f SF280 %.2f'%(n,A,q*A*34.6/1e3,q*A*34.6/1e3/115.2,q*A*34.6/1e3/230.4))
print('  land shear at 280: %.1f MPa'%(230.4e3/34.6/(pi*D*5.8)))
# hot radial tension: free gap mismatch d closed elastically by ring (steel, 1.7 rim + teeth ~2.3) and shell (al 2.2..5.4)
for dT in (45,):
    d=(23.6-11.5)*1e-6*34.6*dT*1e3
    for ts,ta in((1.7,2.2),(2.3,4.5)): c=34.6**2/206e3/ts+34.6**2/71.7e3/ta; print('  +%dK free opening %.1f um radial; film tension if it holds %.1f MPa (rim %.1f, shell %.1f)'%(dT,d,d/1e3/c,ts,ta))
print('=== 2 rotor energy at the end stop, 20 rad/s output, ratio 30.56')
def J(name,rho):
    s=cq.importers.importStep(X+name+'.step').val(); M=cq.Shape.matrixOfInertia(s); c=s.Center(); return (M[2][2]+s.Volume()*(c.x**2+c.y**2))*rho*1e-12*1e-3, s.Volume()*rho/1e6
tot=0
for n,r in(('rotor_hub',7850),('rotor_shaft',7850),('sun1_pinion',7850)):
    j,ms=J(n,r); tot+=j; print('  %-12s %.1f g  J %.2e kg m2'%(n,ms*1e3,j))
Am=pi*(26**2-23.2**2)*.88*17; jm=Am*7550e-9*((26e-3)**2+(23.2e-3)**2)/2; tot+=jm; print('  magnets %.1f g J %.2e'%(Am*7550e-6,jm))
i1=1+75/17;i2=1+79/17;N=i1*i2; jc,_=J('carrier1',7850); mp1=pi*(7.25**2-3.5**2)*7*7850e-9; Jc=jc+4*(mp1+.0015)*11.7e-3**2
Jr=tot*N**2+Jc*i2**2; print('  rotor J %.2e; reflected %.4f + stage-1 carrier %.4f = %.4f kg m2'%(tot,tot*N**2,Jc*i2**2,Jr))
E=.5*Jr*400; print('  energy at 20 rad/s %.1f J'%E)
for k in (2000,5000,10000,20000,40000): print('   series stiffness %6d N·m/rad: peak %.0f N·m (motor off), %.0f with 140 N·m still driving'%(k,20*m.sqrt(Jr*k),140+m.sqrt(140**2+Jr*k*400)))
for T0 in(0,140): print('  stop travel (linear spring) needed to stay at 280 with motor %d: %.1f deg'%(T0,m.degrees(2*E/(280-2*T0) if T0==0 else 0)) if T0==0 else '  with the motor still pushing 140, a linear stop can never stay at 280 (peak >= 2x140 + ...)')
for w in (3,5,8,10): print('  speed %d rad/s: energy %.2f J, linear travel for 280: %.2f deg'%(w,.5*Jr*w*w,m.degrees(Jr*w*w/280)))
print('  landing: 0->20 rad/s in t ms:',[(t,round(Jr*20/t*1e3)) for t in (3,5,10)],'N·m')
print('=== 3 nut M50x0.75, seat 25.7, need net 8.79 kN at 111 N·m +150 N')
K=lambda mu,mh=None:(.75/2/pi+mu*24.756/m.cos(m.radians(30))+(mh or mu)*26.15)/1e3
for mu in (.08,.10,.12,.16,.18,.20,.25): F=110/K(mu)/1e3; print('  mu %.2f: F %.1f kN; opens at %.0f N·m, after 2.3 kN bedding %.0f'%(mu,F,F*25.7/2,(F-2.3)*25.7/2))
F=17.3e3; D1=50-1.0825*.75; d2=50-.6495*.75; 
for turns in (2.13,1.6,1.0): Le=turns*.75; As=pi*D1*turns*(.375+.57735*(d2-D1)); print('  %.1f turns: journal thread shear area %.0f mm2, tau at 17.3 kN %.0f MPa; at mu .08 (%.0f kN) %.0f'%(turns,As,F/As,110/K(.08)/1e3,110/K(.08)*1/As))
print('  bearing width 8 +0/-0.12: nut face lands s65.28..65.40; model thread starts s65.4 (cut depth 1.6 from s67), journal below is ~49.98, nut minor D1 %.2f..49.38 (6H)'%D1)
print('=== 4 6706 as second radial support: Hertz (0.95 kN C0r)')
Dw=2.;Zb=17
def dfl(F): Q=5*F/Zb; return 4.36e-4*Q**(2/3)/Dw**(1/3)*1e3
a=22.0 # lever mm
for Kt in (40e3,100e3,250e3):
  for off in (28-15.,44-2.5,44-15.):
    lo,hi=0,2e4
    for _ in range(60):
        F=(lo+hi)/2; y=dfl(F)+F*(a/1e3)**2/Kt*1e6+F*1.9e-3+F/150.; lo,hi=(F,hi) if y<off else (lo,F)
    print('  RA5008 tilt stiffness %.0f kN·m/rad, offset beyond play %.1f um: force %.0f N, fs %.2f, RA tilt moment %.0f N·m'%(Kt/1e3,off,F,950/F,F*a/1e3))
print('=== 5 planet corner to post root R1')
for z0,lab in((55.6,'planet centred'),(55.85,'planet on pad')):
    # wall at x=0, rim plane s56.1, fillet centre (1 from wall, s55.1)
    dx=.635; cx,cz=dx-1.0,0; px=dx; # planet corner at x=0(gap origin); wall at x=.635; fillet centre x=.635-1, z=55.1
    d=m.hypot(0-(.635-1),z0-55.1); print('  %s: gap %.3f mm'%(lab,1-d))
for Rf in (1.0,1.2):
  g0=.635-.10; d=m.hypot(0-(g0-Rf),55.85-(56.1-Rf)); print('  pocket 0.10 tight, root R%.1f: %.3f; with 0.3x45 planet corner chamfer %.3f'%(Rf,Rf-d,min(Rf-m.hypot(-.3-(g0-Rf),55.85-(56.1-Rf)),Rf-m.hypot(0-(g0-Rf),55.55-(56.1-Rf)))))
print('=== 6 round key wedge'); 
for F,l in((844*1.0,'8 even'),(1690,'4 of 8')):
    for r in(35.0,35.4): ph=m.asin((r-34.1)/1.95); print('  %s contact r%.1f: angle %.0f deg, radial %.0f N per key, bearing %.0f MPa on (36.05-35.0)x5.7'%(l,r,m.degrees(ph),F*m.tan(ph),F/(1.05*5.7)))
print('=== 7 stage-2 flank with tilt: SH ~ 1/sqrt(KHb). ENG FIX C medians 1.16/1.53/1.23 at 280/140/50')
print('=== 8 p6 left in shop note: interference 24-48 um against h5 3-24')
print('=== 9 pulling the trial ring off: axial grip')
def grip(d,L,co,ci,delta,mu=.12):
    H=(co*co+1)/(co*co-1);Hi=(ci*ci+1)/(ci*ci-1); p=delta/1e3/d/((H+.33)/71700+(Hi-.3)/210000); return p,mu*p*pi*d*L
for n,a_ in(('Ø8 seat 7.15 long, 3/13/24 um',(8,7.15,1.85,2.)),('Ø12 in ring 2.45 long, 3/16/29 um',(12,2.45,1.54,1.43))):
    print('  ',n,[tuple(round(v) for v in grip(*a_,dl)) for dl in((3,13,24) if a_[0]==8 else (3,16,29))],'(MPa, N)')
print('=== 10 shank dowels Ø6 r13: %.0f N, bearing %.0f MPa, shear %.0f'%(280e3/4/13,280e3/4/13/48,280e3/4/13/28.27))
print('=== 11 RA5008 stays P0 4961/7190 = %.2f'%(7190/4961))
