from fe import *; from scan import mass
from multiprocessing import Pool
N=79/17+1; N*=71/17+1
def ev(k):
    m=Motor(**k); m.mesh(.003); m.dq(150); lam=m._te[2]; lo,hi=250.,900.
    # amp-turns for 5.15 Nm (140 N·m at eta .93) and 1.65 (45)
    pts=[(q,float(m.dq(q))) for q in(150,350,500,700)]
    q=np.array([0]+[p[0] for p in pts]);t=np.array([0]+[p[1] for p in pts]); T=140/N/.93
    n1=np.interp(T,t,q); n2=np.interp(45/N/.93,t,q); M=mass(m)
    return (k['wt'],k['hy'],k['hm'],k['Rm'],k['alpha'],round(n1),round(copper(m,n1)[0]),round(copper(m,n2)[0],1),round(sum(M)),round(lam*1e3,4))
if __name__=='__main__':
    print('N',N)
    C=[]
    for Rm,Rri in((25.,20.2),(26.,21.2)):
      for wt in(3.9,4.3,4.7):
        for hy in(2.0,2.4):
          for hm in (2.4,2.8):
            C.append(dict(Ns=24,p=11,L=18.,Rm=Rm,Rsi=Rm+.7,Rri=20.2,hm=hm,wt=wt,hy=hy,bo=1.6,ht=.9,alpha=.88))
    with Pool(2) as P: R=P.map(ev,C)
    for r in sorted(R,key=lambda r:r[7]): print(r)
