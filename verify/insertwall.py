"""Wall left outside the wire-insert thread (DIN 8140 M4: tapped major Ø5.007 max, Vargus/Helicoil table). The model only shows the drill hole, so the insert envelope is added here."""
import sys,math,json
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
from OCP.BRepAdaptor import BRepAdaptor_Surface
from measure import Model
R=5.007/2
def check(M,n,lo=1.45,hi=2.15):
    s=M.get(n); I=IntCurvesFace_ShapeIntersector(); I.Load(s.wrapped,1e-6); seen=set(); out=[]
    for f in s.Faces():
        if f.geomType()!='CYLINDER': continue
        c=BRepAdaptor_Surface(f.wrapped).Cylinder(); r=c.Radius(); ax=c.Axis()
        if not(lo<r<hi) or abs(ax.Direction().Z())<.99: continue
        x,y=c.Location().X(),c.Location().Y(); bb=f.BoundingBox(); k=(round(x,1),round(y,1))
        if k in seen or bb.zmax-bb.zmin<4: continue
        seen.add(k); best=(9,)
        for z in (bb.zmin+.6,(bb.zmin+bb.zmax)/2,bb.zmax-.4,bb.zmax-.1):
            for a in range(0,360,4):
                t=math.radians(a); I.PerformNearest(gp_Lin(gp_Pnt(x,y,z),gp_Dir(math.cos(t),math.sin(t),0)),r+.02,12.)
                if I.NbPnt()>=1: best=min(best,(round(I.WParameter(1)-R,3),a,round(z,1)))
        out.append((best[0],round(math.hypot(x,y),2),round(math.degrees(math.atan2(y,x)),1),round(2*r,2),best[1:]))
    return sorted(out)
if __name__=='__main__':
    M=Model(sys.argv[1]); 
    for n in('输出架与小腿法兰','前壳'):
        q=[t for t in check(M,n,1.5,1.75)]; print(n,'M4 螺套孔',len(q),'最薄',q[:1],'FAIL' if q and q[0][0]<.5 else 'PASS')
