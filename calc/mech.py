from gfin import *
S2=stage(.8,17,31,79,11,19.5,.4,4,140/i2,Kg=1.15); S1=stage(.5,17,29,75,7,11.7,.4,4,140/i1/i2/.97,Kg=1.15)
sFE=1000.; sHl=1500.
def rate(S,T,NL,rev=.7,zl=.92):
    r=T/140; sH=S['sH']*sqrt(r); z=zl if NL>1e5 else 1.; yn=YNT(NL)
    return dict(SH=sHl*ZNT(NL)*z/sH,SF_sun=sFE*yn*rev/(S['sF1']*r),SF_planet=sFE*yn*rev/(S['sF2']*r),sH=sH,sF_sun=S['sF1']*r,sF_planet=S['sF2']*r)
for nm,S in(('stage1',S1),('stage2',S2)):
    print(nm,{k:(round(v,3) if isinstance(v,float) else v) for k,v in S.items()})
    for T,NL in((280,1e3),(210,1e3),(140,1e5),(140,1e6),(50,5e7)): print('  ',T,'N·m',f'{NL:.0e}',{k:round(v,2) for k,v in rate(S,T,NL).items()})
C,C0,dp=5100.,7190.,57.
P0=lambda Fr,Fa,M: Fr+.44*Fa+2*M*1e3/dp
for t,a in(('peak all',(1000,150,105)),('leg offset 60',(1000,0,60)),('walk',(500,0,30)),('opposite-side support',(500,150,20))):
    p=P0(*a); print(t,'P0 %.0f fs %.2f'%(p,C0/p),'L10 (P~P0) %.2e rev'%((C/p)**(10/3)*1e6))
print('allowable tilt M for fs=2 with Fr=1000,Fa=150: %.0f; fs1.5: %.0f'%((C0/2-1066)*dp/2e3,(C0/1.5-1066)*dp/2e3))
for nm,S,Cn,C0n in(('K12x15x10',S2,4900.,6100.),('K4x7x7',S1,1740.,1270.)):
    F=2*S['Ft']*1.15; print(nm,'load @140 %.0f N, S0@140 %.2f, S0@280 %.2f, L10@50 %.2e rev, L10@140 %.2e'%(F,C0n/F,C0n/(2*F),(Cn/(F*50/140))**(10/3)*1e6,(Cn/F)**(10/3)*1e6))
F=2*S2['Ft']*1.15; a_=6.0; L=12.7; Mx=F*a_*(2*L-a_)/(2*L); W=pi/32*8**3
for k in(1,2): print('stepped pin neck Ø8 @%d: M %.1f N·m sigma %.0f MPa; Al seat edge pressure %.0f MPa'%(140*k,k*Mx/1e3,k*Mx/W,k*(F/64+6*Mx/(8*64))))
F1=2*S1['Ft']*1.15; print('stage-1 pin Ø4 @140/280: %.0f / %.0f MPa'%(F1*4.2*32/pi/64,2*F1*4.2*32/pi/64))
def FM(d,P_,Re,mu=.12,nu=.9):
    """VDI 2230-1: torsion term 3/2*d2/d0 (fully plastic); checked against the published M4/M5 table"""
    d2=d-.64952*P_; d3=d-1.22687*P_; ds=(d2+d3)/2; return nu*Re*pi/4*ds**2/sqrt(1+3*(1.5*d2/ds*(P_/(pi*d2)+1.155*mu))**2)
def MA(F,d,P_,dk,dh,mu=.12): return F*(.16*P_+.58*(d-.64952*P_)*mu+mu*(dk+dh)/4)/1e3
for n,d,P_ in(('M2',2,.4),('M2.5',2.5,.45),('M3',3,.5),('M4',4,.7),('M5',5,.8)): print(n,'10.9 %.2f kN  12.9 %.2f kN'%(FM(d,P_,940)/1e3,FM(d,P_,1100)/1e3))
def joint(name,n,d,P_,r,T,Re=1100,aA=1.6,mu=.12,lk=5.,fz=.005,red=1.,dk=7.,dh=4.5):
    F0=FM(d,P_,Re)*red; As=pi/4*((2*d-.64952*P_-1.22687*P_)/2)**2; dS=(lk+.9*d)*1e-3/(205e9*As*1e-6); dP=lk*1e-3/(72e9*pi/4*((1.6*d+.3*lk)**2-(1.1*d)**2)*1e-6)
    FZ=fz*1e-3/(dS+dP); Fm=F0/aA-FZ; Tf=n*Fm*mu*r*1e-3; print(name,'FMmax %.0f FMmin %.0f settle %.0f -> %.0f N; MA %.2f N·m; friction %.0f N·m; S vs %.0f: %.2f'%(F0,F0/aA,FZ,Fm,MA(F0,d,P_,dk,dh),Tf,T,Tf/T))
for mu in(.10,.12): 
  joint('output 8xM4 12.9 r18 muT%.2f'%mu,8,4,.7,18.,140,lk=6,mu=mu); joint('thigh 8xM4 12.9 r36.5 muT%.2f'%mu,8,4,.7,36.5,140,lk=6,mu=mu)
joint('case 8xM2.5 cap 12.9 r37',8,2.5,.45,37.,140/i2,lk=16,dk=4.5,dh=2.9); joint('case 8xM2.5 cap 10.9 r37',8,2.5,.45,37.,140/i2,Re=940,lk=16,dk=4.5,dh=2.9)
joint('ring1 6xM2.5 csk 10.9 r23.5',6,2.5,.45,23.5,140/i2*(1-1/i1),Re=940,lk=2,red=.8,dk=5.,dh=2.9)
joint('stator 6xM2.5x30 csk 10.9 r36.9',6,2.5,.45,36.9,140/i2/i1,Re=940,lk=19,red=.8,dk=5.,dh=2.9)
joint('clamp ring 8xM2 csk 10.9 r23.3 (axial only)',8,2,.4,23.3,1e9,Re=940,lk=1.6,red=.8,dk=4.,dh=2.4)
joint('rear cover 4xM2.5 cap 8.8 r33',4,2.5,.45,33,1e9,Re=640,lk=5,dk=4.5,dh=2.9)
for nm,n,d,r,l,T,k in(('output 4xØ5 r12',4,5,12.,6,280,1),('ring gear 8xØ3 r34.6',8,3,34.6,11,280*(1-1/i2),2)):
    f=T/(n*r*1e-3); print(nm,'F %.0f N tau %.0f MPa, bearing %.0f MPa'%(f,f/(pi/4*d*d),k*f/(d*l)))
print('sun1 torsion @280 %.0f MPa, sun2 %.0f'%(16*280/i1/i2*7.65e-3/(pi*(7.65e-3**4-4.5e-3**4))/1e6,16*280/i2*12.24e-3/(pi*(12.24e-3**4-5e-3**4))/1e6))
