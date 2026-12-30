"""Hand calculations. N, mm, MPa. No FE here."""
from math import *
i2=1+79/17; i1=1+75/17
def F(T,n=4,r=19.5): return T*1e3/(n*r)
print('i2 %.4f i1 %.4f'%(i2,i1))
for T in(140,280):
    f=F(T); Ts=T/i2; Tr=T-Ts
    print('\nT=%d: pin force %.0f N each (x1.25 -> %.0f); T sun2 %.1f, T ring2 %.1f N·m; ring dowel (8xØ3,r34.6) %.0f N; Ft mesh(ref r) %.0f N'%(T,f,1.25*f,Ts,Tr,Tr*1e3/8/34.6,f/2))
    print('  output dowel 4xØ5 r12: %.0f N, tau %.0f MPa, mean bearing on 8 mm %.0f, on 6 mm %.0f MPa'%(F(T,4,12),F(T,4,12)/(pi*25/4),F(T,4,12)/40,F(T,4,12)/30))
    W=pi/32*(8**4-4**4)/8; J=pi/64*(8**4-4**4)
    a=56.75-50.1; Lb=50.1-43.1   # planet centre to seat mouth; to ring mid
    for nm,M in(('cantilever',f*a),('far end slope held (guided)',f*a*(2*(a+Lb)-a)/(2*(a+Lb)))):
        print('  pin neck %s: M %.1f N·m, nominal %.0f MPa, +shear %.0f'%(nm,M/1e3,M/W,2*f/(pi/4*48)))
        Le=64.1-56.75; Mm=M+f*Le/2; print('     Al seat: mean %.0f, edge (linear) %.0f MPa'%(f/(8*Le),f/(8*Le)+6*Mm/(8*Le**2)))
    # carrier: radial section between pin holes, disc in-plane shear at r=15
    # torsion of journal section between pin circle and dowels: thickness ~8.5 at r 14.5..15.5
    r=14.7;t=67-57.7; print('  carrier ring shear at r14.7: %.0f MPa (t=%.1f, net 60%%: %.0f)'%(T*1e3/(2*pi*r*r*t),t,T*1e3/(2*pi*r*r*t)/.6))
    q=Tr*1e3/8/34.6; print('  ring dowel: bearing on half slot 1.5x11: %.0f MPa; dowel longitudinal shear 3x11 %.0f MPa'%(q/(1.5*11),q/(3*11)))
    print('  front housing: wall 2.2 ring shear Ø73.6/69.2, no windows %.1f MPa; ribs only (8x5 + 8x6.4 wide): direct shear %.1f, rib bending 9 tall in 16 ribs, h=6,b=5.4: %.0f MPa'%(16*Tr*1e3*73.6/pi/(73.6**4-69.2**4),Tr*1e3/36.5/((8*5+8*6.4)*4.5),Tr*1e3/37/16*4.5*6/(5.4*5.7**2)))
# thigh joint
print('\nthigh dowels 4xØ4 r36.5 @280: %.0f N each, tau %.0f, bearing 6mm %.0f'%(280e3/4/36.5,280e3/4/36.5/(4*pi),280e3/4/36.5/24))
# friction capacity at insert-limited preload
from math import tan
def FM(d,P,Re,mu,nu=.9):
    d2=d-.64952*P;d3=d-1.22687*P;ds=(d2+d3)/2;return nu*Re*pi/4*ds**2/sqrt(1+3*(1.5*d2/ds*(P/(pi*d2)+1.155*mu))**2)
for Re in(640,1100):
    f=FM(4,.7,Re,.12)
    for mu in(.10,.15): print('M4 Rp%d FM %.0f N, min %.0f; slip torque shank r17 mu %.2f: %.0f N·m ; thigh r36.5 %.0f'%(Re,f,f/1.6,mu,8*f/1.6*mu*.017,8*f/1.6*mu*.0365))
# separation under tilting M (shank face): bolts on r17
f=FM(4,.7,1100,.12)/1.6
A=1025.8; I=pi/64*(41.1**4-14**4)
for Fr,Fa,M in((1000,150,105),): print('shank joint: clamp %.0f N -> p0 %.1f MPa; tilt M %.0f N·m at the face -> %.1f MPa at r20.5: %s'%(8*f,8*f/A,M,M*1e3*20.55/I,'separates' if M*1e3*20.55/I>8*f/A-150/A else 'closed'))
I2=pi/64*(80**4-66**4);A2=pi/4*(80**2-61**2)*.7
print('thigh joint p0 %.1f, tilt %.1f'%(8*f/A2,105e3*40/I2))
# case joint 8xM2.5 r36.8 : fall load 5 kN at rear rim, arm 41
f25=FM(2.5,.45,1100,.12)/1.6
print('case joint: M2.5 12.9 residual %.0f N each; fall 5 kN at s0: M=%.0f N·m, bolt extra 2M/(n r)=%.0f N; friction %.0f N vs 5000'%(f25,5000*.0414,2*5000*41.4/8/36.8,8*f25*.12))
I3=pi/64*(80**4-75**4); print('housing barrel at s33: sigma %.0f MPa'%(5000*33*40/I3))
