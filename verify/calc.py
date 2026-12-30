"""Constraint numbers. ISO 286 deviations in um (Miki Pulley page for 3-50 mm; 50-80 mm from the ISO 286-1 table as commonly published, to be checked)."""
from math import *
aAl,aSt,aSi=23.4e-6,11.5e-6,12e-6
H7={3:(0,10),5:(0,12),8:(0,15),12:(0,18),17:(0,18),26:(0,21),37:(0,25),42:(0,25),50:(0,25),66:(0,30),69:(0,30),75:(0,30)}
def fit(n,h,s,note=''):
    lo,hi=h[0]-s[1],h[1]-s[0]; print(f'{n:46s} clearance {lo:+.0f}..{hi:+.0f} um {note}'); return lo,hi
print('--- fits at 20 C')
fit('stator OD75 h6 / housing H7',(0,30),(-19,0))
fit('ring2 / front bore 69.2 g6/H7',(0,30),(-29,-10)); fit('spigot 69.2 h6/H7',(0,30),(-19,0))
fit('61803 OD26 (0/-9) / H7',(0,21),(-9,0)); fit('61803 bore17 (0/-8) / k5',(-8,0),(1,9)); fit('61803 bore17 / js5',(-8,0),(-4,4))
fit('6706 OD37 (0/-11) / H7',(0,25),(-11,0)); fit('6706 bore30 (0/-10) / h5',(-10,0),(-9,0))
fit('RA5008 OD66 (0/-13) / H7',(0,30),(-13,0)); fit('RA5008 bore50 (0/-12) / h5',(-12,0),(-11,0))
fit('pin2 neck 8 p6 in P7 (as modelled)',(-24,-9),(15,24)); fit('pin2 neck 8 h5 in P7 (spec sheet)',(-24,-9),(-6,0))
fit('pin2 body 12 h5 in P7',(-29,-11),(-8,0)); fit('pin2 body 12 h5 in H7',(0,18),(-8,0)); fit('pin1 4 h5 in P7',(-20,-8),(-5,0))
fit('web/shaft 17 H7/p6',(0,18),(18,29)); fit('yoke/web 42.4 H7/p6',(0,25),(26,42)); fit('dowel m6 in H7, 3 mm',(0,10),(2,8)); fit('encoder shaft 3 h6/H7',(0,10),(-6,0))
print('--- temperature growth of clearance (diametral, um)')
g=lambda D,a1,T1,a2,T2: 1e3*D*(a1*(T1-20)-a2*(T2-20))
print('stator/housing, both at 100: %.0f; stator 100 / housing 65: %.0f'%(g(75,aAl,100,aSi,100),g(75,aAl,65,aSi,100)))
print('Al web on steel shaft at 120: %.0f (interference 0..29 at 20 C)'%g(17,aAl,120,aSt,120)); print('steel yoke on Al web at 120: %.0f'%-g(42.4,aAl,120,aSt,120))
print('61803 outer in Al hub at 100: %.0f'%g(26,aAl,100,aSt,100)); print('6706 outer in Al at 100: %.0f'%g(37,aAl,100,aSt,100))
print('RA5008 outer in Al at 100: %.0f; inner on Al journal: %.0f'%(g(66,aAl,100,aSt,100),-g(50,aAl,100,aSt,100)))
print('support ring heated 80 K, hole 12: +%.0f um against 3..29 interference'%(12e3*aAl*80)); print('61803 bore heated 80 K: +%.0f um against 1..17'%(17e3*aSt*80))
print('--- pin2 press fit pressure in 7075 seat (Lame, wall to journal surface ignored)')
def press(d,di,D,delta):
    Kh=((D*D+d*d)/(D*D-d*d)+.33)/72e3; Kp=((d*d+di*di)/(d*d-di*di)-.3)/208e3; p=delta*1e-3/d/(Kh+Kp); return p,p*(D*D+d*d)/(D*D-d*d)
for dl in(3,24,48): print('interference %d um: p %.0f MPa, hoop in seat with D=11 (1.5 mm wall to journal): %.0f MPa'%((dl,)+press(8,4,11,dl)))
print('--- coaxiality: housing to front housing through the spigot, rear 6706')
off=sqrt(24.5**2+10**2+10**2); print('radial offset 6706 seat vs RA5008 seat: worst %.0f um, rss %.0f um; radial play available 6706 (seat + internal 2.5..10 r): %.1f..%.1f um'%(24.5+20,off,2.5,18+10))
print('--- 4-planet sharing (diagonal mode is not removed by any float)')
T,r2,b=140.,19.5e-3,11.; F=T/(4*r2); cg=14.*b/2*1e6  # ISO 6336-1 typical 14 N/(mm um) single tooth, two meshes in series per planet
E=208e9; Ip=pi/64*(12e-3**4-8.4e-3**4); L=12.7e-3; kpin=48*E*Ip/L**3
k=1/(1/cg+1/kpin)
print('F per pin %.0f N at 140; mesh %.0f, pin %.0f, series %.0f N/um'%(F,cg/1e6,kpin/1e6,k/1e6))
for e in(5,10,15,20,30): print('alternating tangential pin error +-%.1f um -> Kgamma %.2f at 140, %.2f at 50 N.m'%(e/2,1+k*e/2*1e-6/F,1+k*e/2*1e-6/(F*50/140)))
print('error for Kg=1.15 at 140: +-%.1f um'%(.15*F/k*1e6))
print('sun float by backlash: j=0.06 -> radial %.0f um; tilt over 19.8 mm for 30 um: %.2f mrad -> %.0f um across 11 mm face'%(1e3*.06/2/sin(radians(20)),30/19.8,30/19.8*11))
print('--- joints'); 
for n,T_,N,r,d,l in(('ring2 8 pins',280*(1-1/5.647),8,34.6,3,11),('ring2 4 pins',280*(1-1/5.647),4,34.6,3,11)):
    f=T_/(N*r*1e-3); print(n,'F %.0f N, shear on the split plane %.0f MPa, bearing in half groove %.0f MPa'%(f,f/(d*l),2*f/(d*l)))
T1=280/5.647*(1-1/5.412)
for N in(4,2):
    f=T1/(N*.0235); print('ring1 %d pins O2: F %.0f N at 280, shear %.0f MPa, bearing in 2.2 web %.0f MPa'%(N,f,f/pi,f/(2*2.2)))
for l in(3.6,4.6): print('stator screw engagement %.1f: pull-out %.2f kN (NASA RP-1228, tau 330)'%(l,pi*2.208*l*330/3/1e3))
print('rotor hub bond O17x2.3: %.1f N.m at 15 MPa vs 4.6 peak / 9.2 shock'%(pi*17*2.3*15*8.5e-3)); print('stator bond O75x17 at 10 MPa: %.0f N.m'%(pi*75*17*10*37.5e-3))
print('encoder shaft tilt: clearance 16 um over 4.3 -> %.2f mm at 47; over 7.9 -> %.2f mm'%(.016/4.3*47,.016/7.9*47))
