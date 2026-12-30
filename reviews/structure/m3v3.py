# front housing: ring-2 torque in the dowel grooves, leg load on the RA5008 seat, held at thigh M4 threads or thigh dowels
import sys; from fe2 import *
h,hf,fil,hold=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
f=STEP+'front_housing.step'
if fil>0:
    import cadquery as cq; w=cq.importers.importStep(f)
    E=[e for e in w.edges('%LINE').vals() if abs(e.tangentAt(0).z)<1e-6 and min(abs(e.Center().z-45.5),abs(e.Center().z-54.5))<1e-3 and np.hypot(e.Center().x,e.Center().y)>34.5 and e.Length()>.5]
    ok=0; s=w.val()
    try: s=s.fillet(fil,E); ok=len(E)
    except Exception as x: print('fillet all failed',x)
    print('  filleted',ok,'edges, valid',s.isValid()); f='/home/claude/redteam-3253/fe/fh_fil3.step'; cq.exporters.export(cq.Workplane(obj=s),f)
m=M('m3'); m.step('fh',f,'al'); gmsh.model.occ.synchronize()
D=[(34.6,0)]
import itertools
fields=[(35.2*np.cos(np.radians(t)),35.2*np.sin(np.radians(t)),z,1.0,hf) for t,z in itertools.product((6.3,-6.3),(45.5,54.5))]+[('cyl',34.6,0,43,56.4,1.2,1.8,max(hf*2,.45)),('cyl',33*np.cos(1.55),33*np.sin(1.55),64.9,65.9,0,1.2,max(hf*1.5,.3))]
if hold=='dowel': fields.append(('cyl',36.5*np.cos(np.radians(11.25)),36.5*np.sin(np.radians(11.25)),60.8,67,1.7,2.5,hf))
m.mesh(h,fields,curv=5); rt=np.load('fe/pinforce_0.023_0_1.npy'); A=0
for k in range(8):
    a=np.pi/4*k; er=np.array([np.cos(a),np.sin(a)]); et=np.array([-er[1],er[0]]); c=34.6*er; v=rt[k][0]*er+rt[k][1]*et; F0=np.linalg.norm(v); d=v/F0
    T=m.tris(lambda x,y,z:(np.hypot(x-c[0],y-c[1])<1.56)&(z>44)&(z<56)&(np.hypot(x,y)>34.62))
    F=m.traction(T,lambda p:np.c_[np.clip((p[:,:2]-c)@d/1.5,0,None)[:,None]*d,0*p[:,0]]); A=A+F*(F0/np.linalg.norm(F.sum(0)))
tz=m.total(A)[1][2]/1e3; A=A*(115.21/tz); J=m.tris(lambda x,y,z:(abs(z-41.4)<1e-3)&(np.hypot(x,y)>36.2)); FJ=m.traction(J,lambda p:np.c_[-p[:,1],p[:,0],0*p[:,0]]); A=A+(FJ*(24.79e3/m.total(FJ)[1][2]) if hold=='thread' else 0); m.add('T140',A); print('  torque applied (ring 115.21 + rear 24.79 if threads) %.1f N·m (rescaled from %.1f)'%(m.total(A)[1][2]/1e3,tz))
# leg: moment about x (axial line load cos along y): half on lip (+z), half through the rear stack to the screw seats (-z); radial 1000 N +y; axial 150
T=m.tris(lambda x,y,z:(abs(z-65.4)<1e-3)&(np.hypot(x,y)<33.01)); F=m.traction(T,lambda p:np.c_[0*p[:,0],0*p[:,0],np.clip(p[:,1],0,None)]); F*=(111e3/2)/abs(m.total(F)[1][0]); B=F
T=m.tris(lambda x,y,z:(abs(z-59)<1e-3)&(y<0)&np.any([np.hypot(x-36.8*np.cos(q),y-36.8*np.sin(q))<2.6 for q in np.radians(22.5+45*np.arange(8))],axis=0)); F=m.traction(T,lambda p:np.c_[0*p[:,0],0*p[:,0],np.clip(p[:,1],None,0)]); F*=(111e3/2)/abs(m.total(F)[1][0]); B=B+F
T=m.tris(lambda x,y,z:(np.hypot(x,y)<33.02)&(np.hypot(x,y)>32.8)&(z>57.5)&(z<65.4)&(y>0)); F=m.traction(T,lambda p:np.c_[p[:,0]*p[:,1],p[:,1]**2,0*p[:,0]]); F*=1000/F.sum(0)[1]; B=B+F
f0,m0=m.total(B); print('  leg case force',f0.round(1),'moment about seat',((m0-np.cross([0,0,61.4],f0))/1e3).round(1)); m.add('leg',B)
if hold=='thread': n=m.nodes(lambda x,y,z:np.any([np.hypot(x-36.5*np.cos(a),y-36.5*np.sin(a))<1.66 for a in np.pi/4*np.arange(8)],axis=0)&(z>59.05)&(z<66.99)); m.fix(n)
else:
    # torque goes out through half of each dowel hole wall only (side that pushes back), axially held at the front face outside the holes
    pp=[]
    for q in range(4):
        a=np.radians(11.25+90*q); c=36.5*np.array([np.cos(a),np.sin(a)]); et=np.array([-np.sin(a),np.cos(a)])
        pp.append((c,et))
    T=np.vstack([m.tris(lambda x,y,z:(np.hypot(x-c[0],y-c[1])<2.03)&(z>61.01)&(z<66.99)) for c,_ in pp]); X=m.xyz
    R=0
    for c,et in pp:
        t=m.tris(lambda x,y,z:(np.hypot(x-c[0],y-c[1])<2.03)&(z>61.01)&(z<66.99)); F=m.traction(t,lambda p:np.c_[np.clip(-(p[:,:2]-c)@et/2,0,None)[:,None]*(-et)*-1,0*p[:,0]]); g=F.sum(0); F=F*(1/np.linalg.norm(g)); s=-np.sign(F.sum(0)[:2]@et); R=R+F*s*0+0
        t2=m.traction(t,lambda p:np.c_[np.clip((p[:,:2]-c)@et/2*-1,0,None)[:,None]*(-et),0*p[:,0]]); R=R+t2/np.linalg.norm(t2.sum(0))
    M0=m.total(R)[1][2]; m.cload={}; # housing mount torque = 140 (ring 115.2 + rear 24.8 through the front joint)
    J=m.tris(lambda x,y,z:(abs(z-41.4)<1e-3)); F=m.traction(J,lambda p:np.c_[-p[:,1],p[:,0],0*p[:,0]]); F*=24.79e3/m.total(F)[1][2]
    m.add('T140_dowels',A+F+R*(-140e3/M0)); print('  dowel case net torque %.3f N·m, per dowel %.0f N'%(m.total(m.cload['T140_dowels'])[1][2]/1e3,140e3/abs(M0)))
    n=m.nodes(lambda x,y,z:(z>66.999)&(abs(np.hypot(x,y)-36.5)<3)); m.fix(n,3,3); i=n[np.argmax(X[n][:,0])]; j=n[np.argmin(X[n][:,0])]; m.fix(np.array([i,j]),2,2); m.fix(np.array([i]),1,1)
U,S=m.solve('/home/claude/redteam-3253/fe/m3v3_%g_%g_%s'%(hf,fil,hold)); X=m.xyz
bd=m.nodes(lambda x,y,z:x==x); R0=np.hypot(X[bd][:,0],X[bd][:,1])
win=bd[(X[bd][:,2]>44.4)&(X[bd][:,2]<55.6)&(np.hypot(X[bd][:,0]-34.6,X[bd][:,1])<6)&(np.hypot(X[bd][:,0]-34.6,X[bd][:,1])>1.6)]
gr=bd[(np.hypot(X[bd][:,0]-34.6,X[bd][:,1])<1.52)]; lip=bd[(X[bd][:,2]>64.6)&(R0<33.6)]; dh=bd[(np.hypot(X[bd][:,0]-36.5*np.cos(np.radians(11.25)),X[bd][:,1]-36.5*np.sin(np.radians(11.25)))<2.05)&(X[bd][:,2]>60.9)]
cs=list(zip(m.cload,U,S)); 
if hold=='thread': cs+=[('T140+leg',U[0]+U[1],S[0]+S[1]),('2xT140+leg',2*U[0]+U[1],2*S[0]+S[1])]
for c,u,s in cs:
    print(' case',c); peak(m,s,win,'window corner at 0 deg'); peak(m,s,gr,'dowel groove at 0 deg'); peak(m,s,lip,'bearing lip corner')
    far=bd[(vm(s[bd])<1e9)]; far=np.setdiff1d(far,m.bc[0][0]) ; peak(m,s,far,'anywhere (not held nodes)',3)
    if hold=='dowel': peak(m,s,dh,'thigh dowel hole')
    q=bd[(abs(R0-33)<.02)&(X[bd][:,2]>57.6)&(X[bd][:,2]<65.3)]; ur=(u[q][:,0]*X[q][:,0]+u[q][:,1]*X[q][:,1])/33*1e3; g=bd[(abs(R0-34.6)<.02)&(X[bd][:,2]<56)]; ug=(u[g][:,0]*X[g][:,0]+u[g][:,1]*X[g][:,1])/34.6*1e3; print('    Ø66 seat radial move um %.1f..%.1f ; Ø69.2 bore %.1f..%.1f ; rear end twist %.2f mrad'%(ur.min(),ur.max(),ug.min(),ug.max(),np.mean((X[g][:,0]*u[g][:,1]-X[g][:,1]*u[g][:,0])/34.6**2)*1e3))
m.close()
