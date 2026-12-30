import sys; from fe2 import *
for h,c,alg in ((2.5,16,1),(2.0,20,1),(1.5,12,1),(2.5,16,10)):
    try:
        m=M('t'); m.step('hs','housing','al'); gmsh.model.occ.synchronize(); gmsh.option.setNumber('Geometry.Tolerance',1e-6)
        g=gmsh.option.setNumber; g('Mesh.MeshSizeMax',h); g('Mesh.MeshSizeFromCurvature',c); g('Mesh.Algorithm3D',alg); g('Mesh.Algorithm',5); gmsh.model.mesh.generate(3); n=len(gmsh.model.mesh.getNodes()[0]); print(h,c,alg,'ok linear nodes',n,flush=True)
    except Exception as x: print(h,c,alg,'FAIL',str(x)[:90],flush=True)
    gmsh.finalize()
