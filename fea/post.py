import numpy as np,sys
from fe import frd,mises,principal
def post(job,T=280,Kg=1.15,arr=None):
    d=np.load('run/%s.npz'%job); X=dict(zip(d['nid'].tolist(),d['x'])); r=arr if arr is not None else frd('run/%s.frd'%job)[-1]; S=r['STRESS']; n=S[:,0].astype(int); P=np.array([X[i] for i in n]); v=mises(S); p=principal(S)
    U=r['DISP']; Up={int(a[0]):a[1:4] for a in U}
    rh=np.hypot(P[:,0]-19.5,P[:,1]); C=np.isin(n,d['car']); Q=np.isin(n,d['pin']); G=np.isin(n,d['ring'])&~Q
    def mx(k,lab,f=v):
        i=np.where(k)[0][np.argmax(f[k])]; print('  %-34s mises %.0f p1 %.0f p3 %.0f @(%.2f,%.2f,%.2f)'%(lab,v[i],p[i,2],p[i,0],*P[i])); return v[i]
    near=C&(rh<5.2)&(P[:,2]<58.); out={}
    out['mouth']=mx(near,'Al seat mouth z<58'); out['mouth_p1']=mx(near,'  same, by tension',p[:,2]); mx(C&(rh<5.2)&(P[:,2]>=58),'Al seat deep'); 
    for off in(.25,.5): mx(C&(P[:,2]<58)&(np.abs(rh-4-off)<.08),'Al seat, %.2f mm under wall'%off)
    rq=np.hypot(P[:,0]-26.5*np.cos(np.radians(39.25)),P[:,1]-26.5*np.sin(np.radians(39.25))); mx(C&(rq<3)&(P[:,2]<52),'post dowel hole'); mx(C&(rq<3)&(P[:,2]>44.8)&(P[:,2]<52),'post dowel hole, 0.7 mm in'); mx(C&(P[:,2]<56.6)&(P[:,2]>53)&(np.hypot(P[:,0],P[:,1])>19.5)&(rh>9.5),'post root'); mx(G&(rq<3),'ring dowel hole'); rs=np.hypot(P[:,0]-13/2**.5,np.abs(P[:,1])-13/2**.5); mx(C&(rs<4)&(P[:,2]>59.5),'shank dowel hole'); mx(C&(rs<4)&(P[:,2]>59.5)&(P[:,2]<66),'shank dowel hole, 1 mm in')
    mx(C&(rh>5.5),'Al rest of carrier'); mx(C&(np.hypot(P[:,0],P[:,1])>24.2)&(np.abs(P[:,1])<4.5),'Al 1.5 mm outer wall')
    out['pin']=mx(Q&(P[:,2]>55.7)&(P[:,2]<58),'pin root'); mx(G,'support ring')
    if 'PE' in r: e=r['PE']; ec=np.isin(e[:,0].astype(int),d['car']); i=np.argmax(np.where(ec,e[:,1],0)); print('  max plastic strain %.4f @'%e[i,1],X[int(e[i,0])], 'share of nodes >0.2%%: %.4f'%((e[:,1]>.002)&ec).mean())
    mid=[Up[i][1] for i in d['pin'] if abs(X[i][2]-49.)<4 and i in Up]; far=[Up[i][1] for i in d['pin'] if X[i][2]<42.0 and i in Up]; print('  pin uy: planet mid %.4f, far end %.4f mm; twist of planets %.3f deg'%(np.mean(mid),np.mean(far),np.degrees(np.mean(mid)/19.5)))
    if arr is None:
      try: 
          a=open('run/%s.dat'%job).read().split(); print('  RF on dowels (half sum) ',a[-3:], 'T about z check in run')
      except Exception as e: print(e)
    if 'CONTACT' in r: c=r['CONTACT']; k=[j for j in range(len(c)) if int(c[j,0]) in X]; pc=c[k][:,4]; XX=np.array([X[int(c[j,0])] for j in k]); q=np.hypot(XX[:,0]-19.5,XX[:,1])<4.2; print('  contact pressure pin/seat max %.0f MPa at z %.2f'%(pc[q].max(),XX[q][pc[q].argmax(),2]))
    out['uy']=float(np.mean(mid)); print(flush=True); return out
if __name__=='__main__': post(*sys.argv[1:2])
