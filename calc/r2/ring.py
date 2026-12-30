import ringfe
from ringfe import *; import sys
def case(name,m,z,x,rt,rf,OD,b,Ft,aw,rload,ng=0,gc=0.,gap=.0,pgap=.0,h=.05,rho=.25,bore=True,k0=None,bond=False):
    """tooth between spaces k0 and k0+1, 4 planets; Ft tangential per planet [N]; rload = load radius (single-pair point)"""
    res=[]
    for kk in (k0 if k0 else (0,)):
        ph=(kk+.5)*2*pi/z; X,T,L,psi,rb=ringmesh(m,z,x,rt,rf,OD,ng,gc,ph,h,rho); F=FE(X,T,L,b); f=np.zeros(2*F.n); R=np.hypot(*X.T)
        for q in range(4):
            a0=ph+q*pi/2; kt=round((a0/(2*pi/z))-.5); ac=(kt+1)*2*pi/z-psi(rload)  # flank of tooth kt+.5 on its high side
            p=rload*np.array([cos(ac),sin(ac)]); d=np.linalg.norm(X[F.bn]-p,axis=1); j=F.bn[d<.12]; w=F.w[j]/F.w[j].sum(); ar=acos(rb/rload)
            t=np.array([-sin(ac),cos(ac)]); r=np.array([cos(ac),sin(ac)]); Fn=Ft/cos(aw); v=Fn*(-cos(ar)*t+sin(ar)*r); f[2*j]+=v[0]*w; f[2*j+1]+=v[1]*w
        con=[]; out=F.bn[R[F.bn]>OD/2-.01]
        if bore: con+= [(i,X[i]/R[i],gap,2e5*F.w[i]) for i in out]
        if ng and not bond:
            for a_ in ringfe.GA(ng,z):
                c=gc/2*np.array([cos(a_),sin(a_)]); d=X-c; r=np.hypot(*d.T); con+=[(i,-d[i]/r[i],pgap,2e5*F.w[i]) for i in F.bn[abs(r[F.bn]-1.5)<.006]]
        else: # tangential restraint spread over OD
            con+=[(i,s*np.array([-X[i,1],X[i,0]])/R[i],-1e3 if False else 0.,2e3*F.w[i]) for i in out for s in(1,)]; con+=[(i,-np.array([-X[i,1],X[i,0]])/R[i],0.,2e3*F.w[i]) for i in out]
        p1,p3=F.solve(f,con); A=np.arctan2(X[:,1],X[:,0]); best=0
        for q in range(4):
            a0=ph+q*pi/2; m_=(R>rf-1.1*m)&(R<rf+.06)&(abs((A-a0+pi)%(2*pi)-pi)<1.1*2*pi/z)&np.isin(np.arange(F.n),F.bn); 
            # exclude load zone
            m_&=(R>rload+.35*m) ; best=max(best,p1[m_].max()); 
        rim=p1[(R>rf-.05)].max(); lo=p3[(R>rf-.3)].min(); res.append((kk,best,rim,lo))
    print(name,'Ft=%.0f'%Ft,[(k,'root %.0f'%a,'rim/groove max %.0f'%c,'min %.0f'%d) for k,a,c,d in res],flush=True); return max(r[1] for r in res)
if __name__=='__main__':
    Ft=140e3/4/5.6470588/6.8; print(Ft)
    A2=dict(m=.8,z=79,x=.392,rt=31.115,rf=32.915,OD=69.2,b=12.,aw=0,rload=31.75)
    A2['aw']=acos((79-31)*.4*cos(AL)/19.5)
    case('ring2 h.08',Ft=Ft,h=.08,gap=0.,**A2); case('ring2 h.05',Ft=Ft,h=.05,gap=0.,**A2); case('ring2 h.03',Ft=Ft,h=.03,gap=0.,**A2)
