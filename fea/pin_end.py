"""Planet pin alone, linear, neck cylinder fixed: comparison with hand + built-in; mesh study at the R0.8 root."""
import cadquery as cq,numpy as np,sys
from fe import *
pin=cq.importers.importStep('step/pin20.step').intersect(cq.Workplane('XY').box(20,20,60).translate((10,0,0))).val(); res=[]
def run(h,job,fix='neck'):
    sz=lambda x,y,z: h+.45*max(0,np.sqrt(max(0,abs(x)-1.2)**2+(abs(y)-4.35)**2+(z-11.75)**2)-.6)
    m=Mesh([('pin',[pin])],sz,h,1.5); print(len(m.nid),flush=True); assert len(m.nid)<130000; f=open('run/%s.inp'%job,'w'); base(f,m)
    neck=m.surf(cylf(m,(0,0),4.,12.,19.31)); body=m.surf(cylf(m,(0,0),6.))
    f.write('*NSET, NSET=FIX\n'); fx=m.nodes(neck); 
    if fix=='end': fx=[n for n in m.nid if m.P(n)[2]>19.299]
    wr(f,fx)
    f.write('*MATERIAL, NAME=ST\n*ELASTIC\n210000,0.3\n*SOLID SECTION, ELSET=Epin, MATERIAL=ST\n*BOUNDARY\nFIX,1,3\n'); f.writelines('%d,1,1\n'%n for n in m.nid[abs(m.x[:,0])<1e-6])
    F=m.load(body,lambda x,n:np.where((abs(x[:,2:3]-5.5)<5)&(n[:,1:2]<0),1.,0.)*n[:,1:2]*n*-1,total=(0,1795,0))
    F[:,1]=abs(F[:,1]); F[:,0]=0
    F*=1795/F[:,1].sum(); M0=(F[:,1]*(m.x[:,2]-5.5)).sum()
    f.write('*STEP\n*STATIC\n*CLOAD\n'); cload(f,m,F); f.write('*NODE FILE\nU,RF\n*EL FILE\nS\n*NODE PRINT, NSET=FIX, TOTALS=ONLY\nRF\n*END STEP\n'); f.close()
    ccx(job); r=frd('run/%s.frd'%job)[-1]; S=r['STRESS']; X=m.P(S[:,0].astype(int)); v=mises(S); rr=np.hypot(X[:,0],X[:,1]); a=(X[:,2]>11.2)&(X[:,2]<12.4)&(rr>3.9)
    p1=principal(S)[:,2]; i=np.argmax(np.where(a,v,0)); j=np.argmax(np.where(a,p1,0)); RF=open('run/%s.dat'%job).read().split()[-3:]
    print('h=%.3f nodes %d el %d fillet mises %.0f @(%.2f,%.2f,%.2f) p1 %.0f tip u %.4f RF %s'%(h,len(m.nid),len(m.el['pin']),v[i],*X[i],p1[j],np.abs(r['DISP'][:,2]).max(),RF),'load offset M %.1f'%M0,'overall max %.0f at z %.2f'%(v.max(),X[v.argmax(),2]),flush=True); return v[i],p1[j]
H=(.09,.135,.20,.30); R=[run(h,'pend_%d'%(h*1000),'end') for h in H]
for k in(0,1): print(gci(H[:3],[r[k] for r in R[:3]]))
