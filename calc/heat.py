"""Same-torque same-speed copper + iron loss: this design vs G1-knee baseline."""
from fe import *; import sys,json
from multiprocessing import Pool
from matplotlib.tri import Triangulation
from scipy.interpolate import RegularGridInterpolator
Bt=np.array([0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.,1.1,1.2,1.3,1.4,1.5]); Ft=np.array([0,50,400,700,1000])
W=np.array([[0]*16,[0,.02,.06,.11,.18,.25,.34,.44,.54,.66,.80,.96,1.15,1.40,1.69,2.02],[0,.16,.66,1.39,2.31,3.41,4.64,6.05,7.60,9.32,11.2,13.4,16.1,19.6,23.5,28.],[0,.37,1.45,3.03,5.04,7.41,10.2,13.3,16.8,20.6,24.9,29.7,35.3,42.,50.4,59.9],[0,.64,2.42,5.06,8.38,12.4,17.1,22.4,28.3,35.,42.4,50.7,60.2,71.5,85.7,102.]])
def wkg(B,f):
    B=np.asarray(B); lo=np.minimum(B,1.5); w=np.array([np.interp(lo,Bt,r) for r in W]); w=np.array([np.interp(f,Ft,w[:,i]) for i in range(len(lo))]); return w*np.where(B>1.5,(B/1.5)**2,1)
OURS=dict(Ns=24,p=11,L=17.,Rm=26.,Rsi=26.7,Rri=21.2,hm=2.8,wt=3.8,hy=2.0,bo=1.6,ht=.9,alpha=.88)
G1=dict(Ns=18,p=8,Rso=37.5,L=20.,Rm=25.,Rsi=25.7,hm=2.5,Rri=20.,alpha=.86,wt=5.4,hy=3.0,bo=2.,ht=1.)
def job(a):
    name,k,npos,NIs=a; m=Motor(**k); ts=2*pi/m.Ns
    # sample points on 1/2 of the stator (all phases), polar grid
    R=np.linspace(m.Rsi+.05,m.Rso-.05,26); A=(np.arange(m.Ns*16)+.5)*2*pi/(m.Ns*16); RR,AA=np.meshgrid(R,A); px,py=(RR*np.cos(AA)).ravel(),(RR*np.sin(AA)).ravel(); w=RR.ravel()*(R[1]-R[0])*(A[1]-A[0])
    B={q:[] for q in NIs}; T={q:[] for q in NIs}; lam=[]; reg=None
    for i in range(npos):
        m.mesh(.003+i*pi/m.p/npos); tf=Triangulation(*m.xy.T,m.T).get_trifinder(); e=tf(px,py); 
        if reg is None: reg=(e>=0)&(m.reg[e]==3)
        for q in NIs:
            T[q].append(m.dq(q)); B[q].append(np.stack([m.Bx[e],m.By[e]]))
        lam.append(m._te[2])
    out=[]
    for q in NIs:
        b=np.array(B[q]); amp=np.maximum(abs(b).max(0),0); Bp=np.hypot(amp[0],amp[1])[reg]; out.append((q,float(np.mean(T[q])),float(np.ptp(T[q])),Bp))
    P1,mlt,wc=copper(m,1.)
    return name,k,out,w[reg]*m.L*7.6e-6,P1,float(np.mean(lam)),m.Ahalf,mlt
def loss(r,N,Tout,wout,eta=.93,kfe=1.7):
    name,k,out,wt,P1,lam,Ah,mlt=r; T=np.array([o[1] for o in out]); q=np.array([o[0] for o in out],float); Tm=Tout/N/eta
    ni=np.interp(Tm,T,q) if T[0]<=0.02 or Tm>T[0] else q[1]*Tm/T[1]
    f=k['p']*wout*N/2/pi; pf=[ (wkg(o[3],f)*wt).sum() for o in out]; pfe=kfe*np.interp(ni,q,pf); return ni,P1*ni**2,pfe,Tm,f
if __name__=='__main__':
    NG=22.5; NO=(1+79/17)*(1+75/17)
    qs=[0,100,200,350,550,750,950]
    jobs=[('ours',OURS,6,qs),('ours wt4 hy2.2',dict(OURS,wt=4.,hy=2.2),6,qs),('g1',G1,6,qs)]
    with Pool(2) as P: R=P.map(job,jobs)
    import pickle; pickle.dump(R,open('heat.pkl','wb'))
    for r in R: print(r[0],[(o[0],round(o[1],2),round(o[2],2)) for o in r[2]],'P1',r[4],'lam/turn',r[5],'Ahalf',r[6],'mlt',r[7],'stator kg',r[3].sum())
    for To,wo in((140,.5),(100,2),(60,2),(45,3),(30,6),(20,12),(10,18),(5,20)):
        a=[loss(R[0],NO,To,wo),loss(R[1],NO,To,wo),loss(R[2],NG,To,wo)]
        t=[x[1]+x[2] for x in a]; print(To,wo,[ (round(x[0]),round(x[1],1),round(x[2],2)) for x in a],'reduction L16 %.1f%%  L18 %.1f%%'%(100*(1-t[0]/t[2]),100*(1-t[1]/t[2])))
