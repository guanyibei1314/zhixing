# main housing: held at the 8 front M2.5 threads + front face; loads: ring-1 torque on web dowels, stator torque on bore, 6706 load, fall force at the rear rim
import sys; from fe2 import *
h,hf=float(sys.argv[1]),float(sys.argv[2]); m=M('m4'); m.step('hs','housing','al'); gmsh.model.occ.synchronize()
rd=[23.5*np.array([np.cos(np.radians(15+90*i)),np.sin(np.radians(15+90*i))]) for i in range(4)]
gmsh.option.setNumber('Mesh.Algorithm',5)
for cv in (6,7,8,10,16):
    try: m.mesh(h,[('cyl',*rd[0],36.9,39.4,.8,1.7,hf),('cyl',38.2,0,12.8,41.4,0,3,hf*2),('cyl',0,0,36.9,41.5,18.3,20.8,hf*2)],curv=cv); break
    except Exception as x: print('  mesh retry',cv,str(x)[:60]); gmsh.model.mesh.clear()
X=m.xyz
bd=m.nodes(lambda x,y,z:x==x); A=0
for c in rd:
    r=np.linalg.norm(c); et=np.array([-c[1],c[0]])/r; T=m.tris(lambda x,y,z:(np.hypot(x-c[0],y-c[1])<1.02)&(z>37)&(z<39.2)); F=m.traction(T,lambda p:np.c_[np.clip((p[:,:2]-c)@et,0,None)[:,None]*et,0*p[:,0]]); A=A+F*(20.21e3/4/r/np.linalg.norm(F.sum(0)))
T=m.tris(lambda x,y,z:(np.hypot(x,y)<37.52)&(np.hypot(x,y)>37.3)&(z>16.2)&(z<33.1)); F=m.traction(T,lambda p:np.c_[-p[:,1],p[:,0],0*p[:,0]]); A=A+F*(4.58e3/m.total(F)[1][2]); m.add('T140_rear_reaction',A)
T=m.tris(lambda x,y,z:(np.hypot(x,y)<18.52)&(np.hypot(x,y)>18.3)&(z>37.4)&(x>0)); F=m.traction(T,lambda p:np.c_[p[:,0]**2,p[:,0]*p[:,1],0*p[:,0]]); m.add('6706_1000N',F*(1000/F.sum(0)[0]))
# fall: 5 kN radial on the rear joint face, spread over +/-35 deg, plus nothing from the stiffening of the stator core (left out = conservative)
T=m.tris(lambda x,y,z:(abs(z-12.8)<1e-3)&(x>0)&(abs(np.degrees(np.arctan2(y,x)))<35)); F=m.traction(T,lambda p:np.c_[-1+0*p[:,0],0*p[:,0],0*p[:,0]]); m.add('fall_5kN',F*(5000/abs(F.sum(0)[0])))
n=m.nodes(lambda x,y,z:(abs(z-41.4)<1e-3)&(np.hypot(x,y)>35)); m.fix(n); held=n
U,S=m.solve('/home/claude/redteam-3253/fe/m4v3_%g'%hf)
for (c,F),u,s in zip(m.cload.items(),U,S):
    print(' case',c,' applied Mz %.2f N·m'%(m.total(F)[1][2]/1e3)); free=np.setdiff1d(bd,bd[X[bd][:,2]>40.9]); peak(m,s,free,'anywhere below joint',3)
    d=bd[np.hypot(X[bd][:,0]-rd[0][0],X[bd][:,1]-rd[0][1])<1.02]; peak(m,s,d,'ring-1 dowel hole'); g=bd[(X[bd][:,2]<37)]; peak(m,s,g,'barrel/grooves')
    q=bd[(abs(np.hypot(*X[bd][:,:2].T)-18.5)<.02)&(X[bd][:,2]>37.5)]; w=u[q]; 
    A_=np.c_[np.ones(len(q)),0*q,X[q][:,2]-39.4]; print('    6706 seat mean move (um) %s, twist %.2f mrad'%(np.round(w.mean(0)*1e3,1),np.mean((X[q][:,0]*w[:,1]-X[q][:,1]*w[:,0])/18.5**2)*1e3))
m.close()
