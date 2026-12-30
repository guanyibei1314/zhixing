from OCP.BRepAdaptor import BRepAdaptor_Surface
import cadquery as cq, math, numpy as np
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as D
E='/home/claude/agent-EdjGla/design/exports/'
L=lambda n: cq.importers.importStep(E+n+'.step')
def cyls(s):
    out=[]
    for f in s.faces('%CYLINDER').vals():
        c=BRepAdaptor_Surface(f.wrapped).Cylinder(); p=c.Axis().Location(); b=f.BoundingBox()
        out.append((round(c.Radius(),3),round(math.hypot(p.X(),p.Y()),3),round(math.degrees(math.atan2(p.Y(),p.X())),1),round(b.zmin,2),round(b.zmax,2),f))
    return out
r=L('ring2')
# section at mid height: radial thickness between outer boundary and tooth-space root, by angle
sec=r.val()
from OCP.gp import gp_Pnt,gp_Dir,gp_Lin
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector as I
it=I(); it.Load(sec.wrapped,1e-6)
def ray(a,z=50):
    c,s=math.cos(a),math.sin(a); it.Perform(gp_Lin(gp_Pnt(0,0,z),gp_Dir(c,s,0)),0,100)
    return sorted(it.WParameter(i) for i in range(1,it.NbPnt()+1))
A=np.radians(np.arange(0,360,0.05)); T=[]
for a in A:
    h=ray(a); T.append((h[1]-h[0],math.degrees(a),h[0],h[1]) if len(h)>=2 else (9,math.degrees(a),0,0))
T=np.array(T)
for k in range(8):
    m=abs((T[:,1]-45*k+180)%360-180)<4; t=T[m]; i=t[:,0].argmin(); print('ring2 near dowel %d deg: min radial web %.3f mm at %.2f deg (r %.3f..%.3f)'%(45*k,*t[i]))
m=np.ones(len(T),bool)
for k in range(8): m&=abs((T[:,1]-45*k+180)%360-180)>4
print('ring2 away from dowels: rim %.3f'%T[m][:,0].min())
for n in ['output_carrier','front_housing','carrier1','support_ring']:
    c=cyls(L(n)); print('==',n)
    seen=set()
    for x in sorted(c,key=lambda q:(q[0],q[1])):
        k=(x[0],x[1],x[3],x[4])
        if k in seen: continue
        seen.add(k); print('  r=%.3f at R=%.3f ang=%.1f z=%.2f..%.2f'%x[:5])
s=L('output_carrier'); fs=cyls(s)
def g(n,m): return D(n.wrapped,m.wrapped).Value()
pin=[f for f in fs if abs(f[0]-4)<.01 and abs(f[1]-19.5)<.01 and abs(f[2])<1][0][5]
for f in fs:
    if f[5].wrapped.IsSame(pin.wrapped): continue
    d=g(pin,f[5]); 
    if d<3.5: print('carrier pin hole -> r=%.2f R=%.2f ang=%.1f z=%.1f..%.1f gap %.3f'%(*f[:5],d))
