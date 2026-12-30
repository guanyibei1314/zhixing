# fall: 5 kN on the outer rim, housing + bulkhead + stator yoke (plain 2 mm steel ring, teeth left out) glued; held at front face
import sys; from fe2 import *
h,hf=float(sys.argv[1]),float(sys.argv[2]); m=M('m5'); occ=gmsh.model.occ; m.step('hs','housing','al'); m.step('bk','bulkhead','al')
a=occ.addCylinder(0,0,16.2,0,0,17,37.5); b=occ.addCylinder(0,0,16.2,0,0,17,35.5); o,_=occ.cut([(3,a)],[(3,b)])
sc=[(3,occ.addCylinder(36.9*np.cos(q),36.9*np.sin(q),16,0,0,18,1.55)) for q in np.radians(60*np.arange(6))]; o,_=occ.cut(o,sc); m.vol['st']=[[x for x in o if x[0]==3],'st']; m.glue()
gmsh.option.setNumber('Mesh.Algorithm',5)
for cv in (6,7,8,10,14):
    try: m.mesh(h,[('cyl',38.6,0,10.3,20,0,2.5,hf)],curv=cv); break
    except Exception as x: print('  retry',cv,str(x)[:60]); gmsh.model.mesh.clear()
X=m.xyz
for nm,ang,z0,z1 in (('rim at 0deg (over screw slot)',0,10.3,16.7),('rim at 30deg (between slots)',30,10.3,16.7)):
    d=np.array([np.cos(np.radians(ang)),np.sin(np.radians(ang))])
    T=m.tris(lambda x,y,z:(np.hypot(x,y)>39.6)&(z>z0)&(z<z1)&((x*d[0]+y*d[1])/np.hypot(x,y)>np.cos(np.radians(10)))); F=m.traction(T,lambda p:np.c_[-d[0]+0*p[:,0],-d[1]+0*p[:,0],0*p[:,0]]); m.add(nm.replace(' ','_'),F*(5000/np.linalg.norm(F.sum(0))))
n=m.nodes(lambda x,y,z:(abs(z-41.4)<1e-3)&(np.hypot(x,y)>35),'hs'); m.fix(n); U,S=m.solve('/home/claude/redteam-3253/fe/m5_%g'%hf)
for (c,F),u,s in zip(m.cload.items(),U,S):
    print(' case',c)
    for k in ('hs','bk','st'):
        q=np.unique(m.el[k][1]); q=q[(X[q][:,2]<40.5)]; peak(m,s,q,k,2); v=np.sort(vm(s[q]))[::-1]; print('      nodes over 503 MPa: %d of %d'%((v>503).sum(),len(q)))
    q=np.unique(m.el['hs'][1]); print('    max move %.0f um'%(np.linalg.norm(u[q],axis=1).max()*1e3))
m.close()
