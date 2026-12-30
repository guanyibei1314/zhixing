import cadquery as cq
E='/home/claude/redteam-3253/r4/exports/'
for p,rho in [('output_carrier',2.81),('support_ring',2.81),('pin2',7.81),('ring2',7.75),('lock_nut',7.85),('rotor_hub',7.85),('rotor_shaft',7.85),('sun1_pinion',7.85),('carrier1',7.85),('front_housing',2.81)]:
    s=cq.importers.importStep(E+p+'.step'); b=s.val().BoundingBox()
    print(p,s.val().ShapeType(),len(s.solids().vals()),'valid',s.val().isValid(),'V=%.0f m=%.1fg'%(s.val().Volume(),s.val().Volume()*rho/1000),'x[%.2f %.2f] y[%.2f %.2f] z[%.2f %.2f]'%(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax),'faces',len(s.faces().vals()))
