"""Encoder interface: field, cross-talk and the angle errors they cause. Vector model, no iron, no calibration."""
from field import *
import json,sys
ELEC=11
def case(name,R,t,gap,pp,rs=13.6,Brd=1.17,ring_gap=.1):
    on=out(gap,Brd,R,t); d=(gap+.3)*mm; P=np.array([rs*mm,0,-d]); a=ringB(Brd,0,R*mm,0,t*mm,P); b=ringB(Brd,0,R*mm,0,t*mm,P,np.pi/2); x=max(np.hypot(a[0],a[1]),np.hypot(b[0],b[1]))
    dr=(ring_gap+.3)*mm; c=ringp(1.2,9*mm,11*mm,0,2*mm,np.array([.1*mm,0,-dr]),0,pp); xo=np.hypot(c[0],c[1])
    r=ringp(1.2,9*mm,11*mm,0,2*mm,np.array([rs*mm,0,-dr]),0,pp); q=ringp(1.2,9*mm,11*mm,0,2*mm,np.array([rs*mm,0,-dr]),np.pi/2,pp); lo=min(abs(r[0]),abs(q[1]))
    eo=np.degrees(np.arcsin(min(1,xo/on))); er=np.degrees(np.arcsin(min(1,x/lo)))/pp
    print(f'{name:34} on-axis {on:5.0f} mT | ring->output {xo:4.1f} mT = {eo:4.1f} deg at the knee | rotor sensor {abs(r[0]):.0f}/{abs(q[1]):.0f} mT, disc->rotor {x:.1f} mT = {er:.1f} deg mech = {er*ELEC:.0f} deg elec')
    return dict(on=on,eo=eo,er_elec=er*ELEC)
if __name__=='__main__':
    case('saved: D6x2.5 N42 gap1.0, 1pp',3,2.5,1.,1,Brd=1.28)
    case('D5x2.5 N35 gap2.0, 1pp',2.5,2.5,2.,1)
    case('D5x2.5 N35 gap2.0, 2pp',2.5,2.5,2.,2)
    for D,t,g in((4,2,1.2),(4,1.5,1.2),(4,1.5,1.),(4,2,1.5),(3,2,1.),(3,1.5,.8)): case(f'D{D}x{t} N35 gap{g}, 2pp',D/2,t,g,2)
