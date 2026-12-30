"""Front housing (round 3): torque from bonded ring 2 (or keys), rear-housing reaction, leg loads on RA5008 seat, held at the 8 thigh inserts only. Own solver, then CalculiX on the same mesh."""
import cadquery as cq,numpy as np,sys,argparse,scipy.sparse as sp,time,pfe
from fe import *
ap=argparse.ArgumentParser();A=ap.add_argument;A('job');A('--h',type=float,default=.7);A('--hg',type=float,default=2.2);A('--T',type=float,default=280);A('--keys',type=int,default=0);A('--leg',type=float,default=0.);A('--ccx',type=int,default=0);A('--dir',type=float,default=22.5);A('--part',default='step3/front_housing.step');A('--focus',default='all')
a=ap.parse_args(); s=cq.importers.importStep(a.part); W=cq.Workplane
for k in range(8): t=np.pi/4*k; s=s.cut(W('XY',origin=(36.5*np.cos(t),36.5*np.sin(t),59)).circle(2.45).extrude(8))
def sz(x,y,z):
    r=np.hypot(x,y); t=np.degrees(np.arctan2(y,x))%45; tk=min(t,45-t); tb=abs(t-22.5); d=9.
    if a.focus in('all','key'): d=min(d,np.hypot(np.hypot(r-34.6,np.radians(tk)*35)-1.6,0) if z<51.5 else 9)
    if a.focus in('all','cb'): d=min(d,max(0,np.hypot(r-36.8,np.radians(tb)*36.8)-2.6)+max(0,58.-z)*.7)
    if a.focus in('all','lip'): d=min(d,np.hypot(r-33,z-65.4))
    return min(a.hg,a.h+.45*max(0,d-.4))
m=Mesh([('fh',[s.val()])],sz,a.h,a.hg); x=m.x; print(a.job,'nodes',len(x),'el',len(m.el['fh']),'fixed',m.nfix,flush=True); assert len(x)<190000
q=m.ix[m.el['fh']]; T3=a.T*(1-1/5.6470588)*1e3; T1=a.T/5.6470588*1e3
cy=lambda R,z0,z1:m.surf(cylf(m,(0,0),R,z0,z1,tol=5e-3))
F=np.zeros((len(x),3)); er=lambda P:np.c_[P[:,0],P[:,1],0*P[:,0]]/np.hypot(P[:,0],P[:,1])[:,None]; et=lambda P:np.c_[-P[:,1],P[:,0],0*P[:,0]]/np.hypot(P[:,0],P[:,1])[:,None]
bore=cy(34.6,41.,57.8); assert bore; mom=lambda F:(x[:,0]*F[:,1]-x[:,1]*F[:,0]).sum()
if not a.keys: f=m.load(bore,lambda P,n:np.where((P[:,2:3]>50.2)&(P[:,2:3]<56),1.,0)*et(P)); F+=f*T3/mom(f)
else:
    ks=[t for k in range(8) for t in m.surf(cylf(m,(34.1*np.cos(np.pi/4*k),34.1*np.sin(np.pi/4*k)),2.,41.,50.5,tol=5e-3))]; assert len(ks)>=8,len(ks)
    # contact pressure ~ cos on the loaded side of each round key; keys chosen: a.keys of 8
    def tr(P,n):
        k=np.round(np.degrees(np.arctan2(P[:,1],P[:,0]))/45)%8; c=np.c_[34.1*np.cos(k*np.pi/4),34.1*np.sin(k*np.pi/4)]; d=(P[:,:2]-c)/2.; e=np.c_[-np.sin(k*np.pi/4),np.cos(k*np.pi/4)]; p=np.clip((d*e).sum(1),0,None)*(np.isin(k,np.arange(0,8,8//a.keys)))*(P[:,2]>44); return np.c_[d*p[:,None],0*p]
    f=m.load(ks,tr); F+=f*T3/mom(f)
rear=m.surf(planef(m,41.4)); f=m.load(rear,lambda P,n:et(P)); F+=f*T1/mom(f)
if a.leg:
    al=np.radians(a.dir); seat=cy(33.,57.6,65.5); f=m.load(seat,lambda P,n:np.clip(er(P)@np.array([np.cos(al),np.sin(al),0]),0,None)[:,None]*er(P)); F+=f*1000*a.leg/np.hypot(*f.sum(0)[:2])
    lip=m.surf(planef(m,65.4,lambda c:True)); assert lip; M_=105e3*a.leg; qz=4*M_/(np.pi*63.5**2)
    cc=lambda P:np.cos(np.arctan2(P[:,1],P[:,0])-al)
    f=m.load(lip,lambda P,n:np.where(np.hypot(P[:,0],P[:,1])<33.01,np.clip(cc(P),0,None),0)[:,None]*np.array([[0,0,1.]])); f*=qz*31.75*2/f[:,2].sum(); F+=f          # + side: bearing pushes the lip outwards
    f2=m.load(bore,lambda P,n:np.where(P[:,2]>50.2,np.clip(-cc(P),0,None),0)[:,None]*np.array([[0,0,-1.]])); f2*=qz*31.75*2/abs(f2[:,2].sum()); F+=f2
    f=m.load(lip,lambda P,n:np.where(np.hypot(P[:,0],P[:,1])<33.01,1.,0)[:,None]*np.array([[0,0,1.]])); F+=f*150*a.leg/f[:,2].sum()
ins=[t for k in range(8) for t in m.surf(cylf(m,(36.5*np.cos(np.pi/4*k),36.5*np.sin(np.pi/4*k)),2.45,58.9,67.1,tol=5e-3))]; fix=m.ix[m.nodes(ins)]; print('applied: force',F.sum(0).round(1),'Mz %.1f N·m'%(mom(F)/1e3),'Mtilt %.1f'%(np.hypot((x[:,1]*F[:,2]-(x[:,2]-61.4)*F[:,1]).sum(),((x[:,2]-61.4)*F[:,0]-x[:,0]*F[:,2]).sum())/1e3))
t0=time.time(); K=pfe.assemble(x,[(q,71700.,.33)]); nd=3*len(x); fd=np.zeros(nd,bool); fd[(3*fix[:,None]+np.arange(3)).ravel()]=True; fr=np.where(~fd)[0]; u=np.zeros(nd); u[fr]=pfe.Solver()(K[fr][:,fr].tocsr(),F.ravel()[fr]); R=(K@u-F.ravel()).reshape(-1,3)[fix]; print('solved %.0fs; reaction'%(time.time()-t0),R.sum(0).round(2),'Mz %.2f'%((x[fix,0]*R[:,1]-x[fix,1]*R[:,0]).sum()/1e3))
u=u.reshape(-1,3); S,_=pfe.nodal_stress(x,q,u,71700.,.33); row=np.c_[np.arange(len(x)),S]
def rep(row,lab):
    i0=row[:,0].astype(int); P=x[i0]; v=mises(row); p=principal(row); r=np.hypot(P[:,0],P[:,1]); t=np.degrees(np.arctan2(P[:,1],P[:,0]))%45; tk=np.minimum(t,45-t); di=np.hypot(r-36.5,np.radians(tk)*36.5); far=(di>3.4)|(P[:,2]<58.3)
    for nm,k in(('key slot',(P[:,2]<51)&(np.hypot(r-34.1,np.radians(tk)*34.1)<2.6)),('counterbore wall',(np.abs(t-22.5)*np.pi/180*36.8<3)&(P[:,2]>56)&far),('lip root',(np.hypot(r-33,P[:,2]-65.4)<.7)&far),('window/pocket band',(P[:,2]>44)&(P[:,2]<57.2)&(r>35.2)),('anything away from inserts',far)):
        if k.any(): i=np.where(k)[0][np.argmax(v[k])]; print('  %s %-26s mises %.1f p1 %.1f @ r%.2f %.1f° z%.2f'%(lab,nm,v[i],p[i,2],r[i],np.degrees(np.arctan2(P[i,1],P[i,0])),P[i,2]))
rep(row,'own'); print('  max displacement %.4f mm; seat centre shift %s'%(np.abs(u).max(),u[m.ix[m.nodes(cy(33.,57.6,65.5))]].mean(0).round(4)))
if a.ccx:
    f=open('run/%s.inp'%a.job,'w'); base(f,m); f.write('*NSET,NSET=FIX\n'); wr(f,m.nid[fix]); f.write('*MATERIAL,NAME=AL\n*ELASTIC\n71700,0.33\n*SOLID SECTION,ELSET=Efh,MATERIAL=AL\n*BOUNDARY\nFIX,1,3\n*STEP\n*STATIC\n*CLOAD\n'); cload(f,m,F); f.write('*NODE PRINT,NSET=FIX,TOTALS=ONLY\nRF\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n'); f.close()
    if ccx(a.job): r_=frd('run/%s.frd'%a.job)[-1]['STRESS']; r_[:,0]=m.ix[r_[:,0].astype(int)]; rep(r_,'ccx')
