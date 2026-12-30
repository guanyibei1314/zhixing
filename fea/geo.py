"""Face finder on STEP parts (cadquery): lists plane/cyl faces with radius and axis position."""
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder,GeomAbs_Plane
def info(f):
    a=BRepAdaptor_Surface(f.wrapped); b=f.BoundingBox(); c=f.Center(); d=dict(A=f.Area(),c=(c.x,c.y,c.z),z0=b.zmin,z1=b.zmax,t='other')
    if a.GetType()==GeomAbs_Cylinder:
        y=a.Cylinder(); p=y.Axis().Location(); d.update(t='cyl',R=y.Radius(),ax=(p.X(),p.Y()),dz=abs(y.Axis().Direction().Z()))
    elif a.GetType()==GeomAbs_Plane: d['t']='plane'
    return d
if __name__=='__main__':
    import sys
    for i,f in enumerate(cq.importers.importStep(sys.argv[1]).faces().vals()):
        d=info(f)
        if d['t']=='cyl' : print(i,'cyl R%.3f ax(%.2f,%.2f) r%.2f z%.2f..%.2f A%.1f'%(d['R'],*d['ax'],(d['ax'][0]**2+d['ax'][1]**2)**.5,d['z0'],d['z1'],d['A']))
        else: print(i,d['t'],'z%.2f..%.2f A%.1f c(%.1f,%.1f)'%(d['z0'],d['z1'],d['A'],*d['c'][:2]))
