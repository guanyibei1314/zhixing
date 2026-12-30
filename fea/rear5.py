"""Rear housing (round 3): fall load 5 kN on the rim with its moment from s0, plus ring 1 + stator reaction 49.6 N·m, held at the 8 case-screw threads only (joint face left free: conservative)."""
import cadquery as cq,numpy as np,sys,pfe
from fe import *
FALL=float(sys.argv[5]); TQ=float(sys.argv[6]); CC=int(sys.argv[7]); job,h,hg=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); s=cq.importers.importStep('step5/housing.step'); foc=sys.argv[4]
def sz(x,y,z):
    r=np.hypot(x,y); t=np.degrees(np.arctan2(y,x))%45; d=9.
    if foc=='tap': d=abs(np.hypot(r-36.8,np.radians(t-22.5)*36.8)-1.)
    return min(hg,h+.45*max(0,d-.6))
W=cq.Workplane; dk=W('XY',origin=(0,0,12.8)).circle(37.5).circle(15).extrude(2.5).val(); st=W('XY',origin=(0,0,16.2)).circle(37.5).circle(35.5).extrude(17)
for k in range(6): st=st.cut(W('XY',origin=(36.9*np.cos(np.pi/3*k),36.9*np.sin(np.pi/3*k),16)).circle(1.55).extrude(18))
m=Mesh([('hs',[s.solids().vals()[0],dk]+st.solids().vals())],sz,h,hg); x=m.x; NM=[k for k in m.el]; q=m.ix[m.el['hs0']]; print(job,len(x),'nodes',flush=True)
R=lambda P:np.hypot(P[:,0],P[:,1]); F=np.zeros((len(x),3)); er=lambda P:np.c_[P[:,0],P[:,1],0*P[:,0]]/R(P)[:,None]; et=lambda P:np.c_[-P[:,1],P[:,0],0*P[:,0]]/R(P)[:,None]
ph=np.radians(22.5); d=np.array([np.cos(ph),np.sin(ph),0.])
out=[t for t,f in m.sf.items() if np.abs(R(m.P(np.unique(f['tri'][:,:3])))-40).max()<5e-3]
f=m.load(out,lambda P,n:np.where((P[:,2:3]<20)&((er(P)@d)[:,None]>np.cos(np.radians(25))),1.,0)*-d[None]); zc=(np.abs(f).sum(1)*x[:,2]).sum()/np.abs(f).sum(); F+=f*FALL/abs((f@d).sum())
end=[t for t in m.surf(planef(m,12.8)) if np.hypot(*m.P(np.unique(m.sf[t]['tri']))[:,:2].T).min()>37.4]; f=m.load(end,lambda P,n:np.outer(P@d,[0,0,1.])); Mz=((x@d)*f[:,2]).sum(); need=FALL*zc; F-=f*need/Mz
web=m.surf(planef(m,37.,lambda c:np.hypot(*c[:2])<35)); assert web; f=m.load(web,lambda P,n:np.where(R(P)[:,None]<26,1.,0)*et(P)); mo=lambda F:(x[:,0]*F[:,1]-x[:,1]*F[:,0]).sum(); F+=f*TQ*1e3/mo(f)
ts=[]
for k in range(8):
    t=np.radians(22.5+45*k)
    for RR in(1.025,1.0,1.05,1.25): ts+=m.surf(cylf(m,(36.8*np.cos(t),36.8*np.sin(t)),RR,33.1,41.5,tol=6e-3))
ts=list(set(ts)); assert len(ts)>=8,len(ts); fc_=m.surf(planef(m,41.4)); assert fc_; fix=np.unique(np.r_[m.ix[m.nodes(ts)],m.ix[m.nodes(fc_)]]); nd=3*len(x); fd=np.zeros(nd,bool); fd[(3*fix[:,None]+np.arange(3)).ravel()]=True; fr=np.where(~fd)[0]
K=pfe.assemble(x,[(m.ix[m.el[k]],*((71700.,.33) if k in('hs0','hs1') else (190000.,.3))) for k in NM]); u=np.zeros(nd); u[fr]=pfe.Solver()(K[fr][:,fr].tocsr(),F.ravel()[fr]); Rr=(K@u-F.ravel()).reshape(-1,3)[fix]; mz=lambda A,X:(X[:,0]*A[:,1]-X[:,1]*A[:,0]).sum()/1e3; print(' torque applied %.2f reaction %.2f'%(mz(F,x),mz(Rr,x[fix]))); print(' applied',F.sum(0).round(1),'reaction',Rr.sum(0).round(1)); S,okk=pfe.nodal_stress(x,q,u.reshape(-1,3),71700.,.33); row=np.c_[m.nid,S][okk]
def rep(row,l):
    P=m.P(row[:,0].astype(int)); v=mises(row); r=np.hypot(P[:,0],P[:,1]); t=np.degrees(np.arctan2(P[:,1],P[:,0]))%45; dt=np.hypot(r-36.8,np.radians(t-22.5)*36.8)
    for n,k in(('away from threads',(dt>1.9)|(P[:,2]<33)),('barrel s13-33',P[:,2]<33.1),('web',(r<33.5)&(P[:,2]>36.5)),('spigot',(P[:,2]>41.5)),('web to shoulder',(r>=33.5)&(r<37)&(P[:,2]>36.5)&(P[:,2]<41.5)&(dt>1.9)),('shoulder outside threads',(dt>1.9)&(P[:,2]>33.2)&(r>34))): i=np.where(k)[0][v[k].argmax()]; print('  %s %-24s mises %.0f @ r%.1f %.0f° z%.1f'%(l,n,v[i],r[i],np.degrees(np.arctan2(P[i,1],P[i,0])),P[i,2]))
rep(row,'own'); print('  max disp %.3f mm'%np.abs(u).max())
if CC:
    f=open('run/%s.inp'%job,'w'); base(f,m); f.write('*NSET,NSET=FIX\n'); wr(f,m.nid[fix]); f.write('*MATERIAL,NAME=AL\n*ELASTIC\n71700,0.33\n*MATERIAL,NAME=FE\n*ELASTIC\n190000,0.3\n')
    for k in NM: f.write('*SOLID SECTION,ELSET=E%s,MATERIAL=%s\n'%(k,'AL' if k in('hs0','hs1') else 'FE'))
    f.write('*BOUNDARY\nFIX,1,3\n*STEP\n*STATIC\n*CLOAD\n'); cload(f,m,F); f.write('*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n'); f.close()
    if ccx(job): r_=frd('run/%s.frd'%job)[-1]['STRESS']; hs=np.unique(m.el['hs0']); rep(r_[np.isin(r_[:,0].astype(int),hs)],'ccx')
