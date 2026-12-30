from math import *
# bonded pinion
D,L=7.5,9.7
for nm,f in(('22°C steady dir',.9*1.*.6*.9),('22°C alternating',.9*.5*.9),('120°C alternating',.9*.5*.9*1.4)): print('bond Ø7.5x9.7 648',nm,'%.1f N·m'%(pi*D*D*L*25*f/2000))
i=(1+79/17)*(1+75/17); print('rotor torque @140 %.2f (eta .97 st2 only path to sun1), @280 %.2f'%(140/i/.94,280/i/.94))
for nm,T in(('140',4.9),('280',9.8)): print(nm,'stub torsion %.0f MPa'%(16*T*D*1e-3/(pi*((D*1e-3)**4-.0045**4))/1e6), 'full toothed bar: flank pressure %.0f MPa (17 teeth, 0.9 deep, 75%%)'%(T/(17*4.3e-3*.9e-3*9.7e-3*.75)/1e6))
# ring 2 bond
D,L=69.2,12.; f=.6*.5*.7; Tb=pi*D*D*L*25*f/2000; print('ring2 bond %.0f N·m vs 115 / 230: %.1f / %.1f'%(Tb,Tb/115.2,Tb/230.4)); d=11.5e-6*69.2*45/2; print('hot 45K radial mismatch %.1f um, bond tension if ring follows %.1f MPa, hoop %.0f MPa'%(d*1e3,206e3*1.7*d/34.6**2,206e3*d/34.6))
# low head M2.5
def FM(d,P_,Re,mu=.12): d2=d-.64952*P_; d3=d-1.22687*P_; ds=(d2+d3)/2; return .9*Re*pi/4*ds**2/sqrt(1+3*(1.5*d2/ds*(P_/(pi*d2)+1.155*mu))**2)
def MA(F,d,P_,dk,dh,mu=.12): return F*(.16*P_+.58*(d-.64952*P_)*mu+mu*(dk+dh)/4)/1e3
for c,Re,k in(('8.8 full',640,1),('08.8 at 80 %',640,.8),('5.8',420,1),('4.8',340,1)): F=FM(2.5,.45,Re)*k; print('ISO 14580 M2.5',c,'F %.0f N, MA %.2f N·m, head pressure %.0f MPa, stator friction %.0f N·m, ring1 6x r23.5 friction %.1f'%(F,MA(F,2.5,.45,4.5,2.9),F/(pi/4*(4.32**2-2.9**2)),6*F/1.6*.12*.0369,6*(F/1.6-574*0-300)*.12*.0235))
# ring safety
import sys
sFG=lambda NL,s=363:2*s*.7*(1.6 if NL<=1e3 else max(1.,1.6*(1e3/NL)**(log(1.6)/log(3000))))
for nm,s0 in(('no grooves, bonded',199),('idle grooves behind teeth',346),('as drawn, pins, tight',381),('as drawn, pins, 25 um play',647)): print('ring2',nm,' '.join('%s: %.0f MPa SF %.2f'%(t,s0*r*K,sFG(n)/(s0*r*K)) for t,r,K,n in(('280',2,1.2*1.2*1.05*.95,1e3),('140/1e5',1,1.42*1.39*1.05,1e5),('50/5e7',50/140,2.*1.87*1.05*.7,5e7))))
for t,r,K,n in(('280',2,1.4,1e3),('140/1e5',1,1.6,1e5)): print('ring1 rim (2D, no flange help)',t,216*r*K,'SF %.2f'%(sFG(n)/(216*r*K)))
