import gmsh,sys
from math import *
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0)
gmsh.model.occ.importShapes(sys.argv[1]); gmsh.model.occ.synchronize()
print('bbox',[round(x,2) for x in gmsh.model.getBoundingBox(-1,-1)])
R=34.6
def tot():
    return sum(gmsh.model.occ.getMass(3,t) for _,t in gmsh.model.getEntities(3))
V0=tot(); vols=gmsh.model.getEntities(3)
# area of bore metal between s a and b: volume of a thin shell 34.6..34.65 cut by the part, divided by 0.05
ax=2
print('axis',ax,'volume cm3',round(V0/1000,2))
def shell(a,b):
    d=[0,0,0]; d[ax]=b-a; p=[0,0,0]; p[ax]=a
    o=gmsh.model.occ.addCylinder(*p,*d,R+.05); i=gmsh.model.occ.addCylinder(*p,*d,R+.001)
    s,_=gmsh.model.occ.cut([(3,o)],[(3,i)]); full=sum(gmsh.model.occ.getMass(*q) for q in s)
    r,_=gmsh.model.occ.intersect(s,vols,removeObject=True,removeTool=False); m=sum(gmsh.model.occ.getMass(*q) for q in r if q[0]==3)
    return m/full
for a,b in((50.2,56.),(44.,50.2),(44.,56.),(45.6,54.4),(54.6,56.),(42.,44.)):
    try: print('s%.1f-%.1f metal behind the ring %.3f'%(a,b,shell(a,b)))
    except Exception as e: print(a,b,e)
