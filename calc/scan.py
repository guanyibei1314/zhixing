from fe import *; import sys,time
from multiprocessing import Pool
def mass(m):
    fe=m.area[m.reg==3].sum()*m.L*7.6e-3; cu=.45*m.Ahalf*2*m.Ns*(copper(m,1)[1]/2)*8.93e-3; mg=m.area[m.reg==2].sum()*m.L*7.55e-3; r=m.area[m.reg==1].sum()*m.L*7.8e-3
    return fe,cu,mg,r
def run(c):
    name,k=c; m=Motor(**k); m.mesh(.003); T1=torque(m,150,pos=(1/24.,)); out=[]
    P1=copper(m,150)[0]; lam=m._te[2]
    for NI in(400,700,1000): 
        T=m.dq(NI); out.append((round(float(T),2),round(copper(m,NI)[0])))
    fe,cu,mg,r=mass(m); wc=copper(m,1)[2]
    return f"{name:34s} Km={T1/sqrt(P1):.4f} Nm/√W wc={wc:.2f} A2={m.Ahalf:.1f} | {out} | g fe{fe:.0f} cu{cu:.0f} mg{mg:.0f} ri{r:.0f} sum{fe+cu+mg+r:.0f}"
base=dict(Ns=18,p=8,Rso=37.5,L=20.,Rm=25.,Rsi=25.7,hm=2.5,Rri=20.,alpha=.86,wt=5.4,hy=3.0,bo=2.,ht=1.)
C=[('G1-like 18/16',base)]
for Ns,p,wt,hy in((24,10,4.2,2.5),(24,11,4.2,2.4),(18,10,5.4,2.6),(24,14,4.0,2.0)):
    C.append((f'{Ns}/{2*p} Rm27.5',dict(Ns=Ns,p=p,wt=wt,hy=hy,L=20.,Rm=27.4,Rsi=28.1,hm=2.6,Rri=22.6,bo=1.6,ht=.9)))
    C.append((f'{Ns}/{2*p} Rm25',dict(Ns=Ns,p=p,wt=wt*.92,hy=hy*.95,L=20.,Rm=25.,Rsi=25.7,hm=2.6,Rri=20.2,bo=1.6,ht=.9)))
if __name__=='__main__':
    t=time.time()
    with Pool(2) as P:
        for r in P.imap(run,C): print(r,flush=True)
    print(time.time()-t)
