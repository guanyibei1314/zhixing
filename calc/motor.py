from heat import *
Nt=11; ap=2; N=(1+79/17)*(1+75/17); m=Motor(**OURS); m.mesh(.003); m.dq(0.); 
te=m._te[1]
def dqlam():
    l=m.lam; a=(2*l[0]-l[1]-l[2])/3; b=(l[1]-l[2])/sqrt(3); return a*cos(te)+b*sin(te),-a*sin(te)+b*cos(te)
k=Nt/ap  # lam_phase = k*lamsum ; NI = Nt*Icoil = Nt/ap*Iph -> Iph=NI/k
tab={}
for q in(0,250,504,650):
    for d in(0,-250,-500):
        T=m.dq(q,d); ld,lq=dqlam(); tab[(q,d)]=(T,ld*k,lq*k)
        if (q,d)==(504,0):
            mg=m.reg==2; kk=np.round((m.Ael-m.th)/(pi/m.p)); ac=m.th+kk*pi/m.p; sg=np.where(kk.astype(int)%2==0,1,-1)
            Bm=(sg*(m.Bx*np.cos(ac)+m.By*np.sin(ac)))[mg]; ar=m.area[mg]; o=np.argsort(Bm); cs=np.cumsum(ar[o])/ar.sum()
            print('magnet B min %.2f T; share below 0.4 T: %.2f%%; 0.3 T %.2f%%'%(Bm.min(),100*ar[Bm<.4].sum()/ar.sum(),100*ar[Bm<.3].sum()/ar.sum()))
lam=tab[(0,0)][1]; Ld=(tab[(0,-250)][1]-lam)/(-250/k); Lq=tab[(250,0)][2]/(250/k); Lqs=tab[(504,0)][2]/(504/k)
P1=copper(m,1.)[0]; Ipk=504/k; R=P1*504**2/(1.5*Ipk**2)
print('lam_pk %.3f mWb, p*lam %.4f, Ld %.1f uH Lq %.1f (sat %.1f), R100 %.1f mΩ R20 %.1f mΩ, Ipk %.1f A = %.1f Arms'%(lam*1e3,lam*m.p,Ld*1e6,Lq*1e6,Lqs*1e6,R*1e3,R*1e3/(1+.00393*80),Ipk,Ipk/sqrt(2)))
qs=np.array([0,250,504,650]); Tq=np.array([tab[(q,0)][0] for q in qs]); lqv=np.array([tab[(q,0)][2] for q in qs])
V=48/sqrt(3)*.95; res=[]
for wo in(0,2,4,6,8,10,12,14,16,18,20,21,22,24):
    we=wo*N*m.p; best=(0,)
    for iq in np.linspace(0,Ipk,184):
        for id_ in np.linspace(0,-60,61):
            if hypot(iq,id_)>Ipk+1e-6: continue
            ni=iq*k; lq=np.interp(ni,qs,lqv); vd=R*id_-we*lq; vq=R*iq+we*(lam+Ld*id_)
            if hypot(vd,vq)<=V:
                T=np.interp(ni,qs,Tq)
                if T>best[0]: best=(T,iq,id_); break
    res.append((wo,round(best[0]*N*.93,1),[round(x,1) for x in best[1:]]))
for r in res: print(r)
print('DC current at 140 N·m, 6 rad/s: %.1f A'%((140*6/.93+441)/48))
print({kk:tuple(round(float(x),5) for x in v) for kk,v in tab.items()})
