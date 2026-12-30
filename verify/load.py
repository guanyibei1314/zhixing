"""Load an exported STEP with names; every solid returned in the actuator frame (z = s, axis on origin)."""
import sys,re,collections
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence,TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
import cadquery as cq
def nm(l):
    a=TDataStd_Name()
    return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else ''
def load(path):
    d=TDocStd_Document(TCollection_ExtendedString('x')); r=STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(path); r.Transfer(d)
    st=XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); out=[]
    def rec(l,loc,name):
        if st.IsReference_s(l):
            ref=TDF_Label(); st.GetReferredShape_s(l,ref); loc2=loc.Multiplied(st.GetLocation_s(l)); return rec(ref,loc2,nm(l) or nm(ref))
        if st.IsAssembly_s(l):
            q=TDF_LabelSequence(); st.GetComponents_s(l,q)
            for i in range(1,q.Length()+1): rec(q.Value(i),loc,name)
            return
        out.append((name,nm(l),cq.Shape.cast(st.GetShape_s(l)).moved(cq.Location(loc))))
    q=TDF_LabelSequence(); st.GetFreeShapes(q)
    for i in range(1,q.Length()+1): rec(q.Value(i),TopLoc_Location(),'')
    # assembly axis: s = -y, x = x, up = z-40  ->  rotate so that z=s
    P=cq.Location(cq.Plane(origin=(0,0,40),xDir=(1,0,0),normal=(0,-1,0))).inverse
    return [(a,b,s.moved(P)) for a,b,s in out]
if __name__=='__main__':
    for a,b,s in load(sys.argv[1]):
        bb=s.BoundingBox(tolerance=1e-3); print(f'{a!r:32}{b!r:26} s {bb.zmin:7.3f}..{bb.zmax:7.3f} x {bb.xmin:7.2f}..{bb.xmax:7.2f} vol {s.Volume():9.2f}')
