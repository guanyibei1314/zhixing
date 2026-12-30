"""J2 elastic-plastic (isotropic, piecewise-linear) for the 7075 carrier in the own solver, Newton with consistent tangent + contact active set."""
import numpy as np,scipy.sparse as sp,pfe,time
PL=np.array([[0,503.],[.01,525.],[.03,545.],[.10,572.],[10.,580.]])
def sy(p): return np.interp(p,PL[:,0],PL[:,1])
def Hp(p): i=np.clip(np.searchsorted(PL[:,0],p,side='right')-1,0,len(PL)-2); return (PL[i+1,1]-PL[i,1])/(PL[i+1,0]-PL[i,0])
class Pl:
    def __init__(s,x,q,E,nu): s.q=q;s.x=x;s.G=E/2/(1+nu);s.D=pfe.Dm(E,nu);s.BB=[pfe.Bmat(x[q],l) for l in pfe.LG]; s.ep=np.zeros((4,len(q),6));s.p=np.zeros((4,len(q))); s.dof=(q[:,:,None]*3+np.arange(3)).reshape(len(q),30); s.I=np.repeat(s.dof,30,1).ravel(); s.J=np.tile(s.dof,(1,30)).ravel(); s.n=3*len(x)
    def upd(s,u,tangent=True):
        ue=u.reshape(-1)[s.dof]; f=np.zeros((len(s.q),30)); K=np.zeros((len(s.q),30,30)) if tangent else None; s.new=[]
        P=np.eye(6); P[:3,:3]-=1/3.
        for g,(B,d) in enumerate(s.BB):
            e=np.einsum('tai,ti->ta',B,ue)-s.ep[g]; st=e@s.D; m=st[:,:3].mean(1); dv=st.copy(); dv[:,:3]-=m[:,None]; q=np.sqrt(1.5*((dv[:,:3]**2).sum(1)+2*(dv[:,3:]**2).sum(1))); p0=s.p[g]; F=q-sy(p0); y=F>0; dp=np.zeros(len(q))
            for _ in range(30): r=(q-3*s.G*dp-sy(p0+dp))*y; dp+=r/(3*s.G+Hp(p0+dp)); dp=np.maximum(dp,0)*y
            N=1.5*dv/np.maximum(q,1e-9)[:,None]; sig=st-(2*s.G*dp)[:,None]*N*np.r_[1,1,1,1,1,1]
            # engineering plastic strain increments: normal N, shear 2N
            de=dp[:,None]*N*np.r_[1,1,1,2,2,2]; s.new.append((s.ep[g]+de,p0+dp,sig)); w=d/24
            f+=np.einsum('tai,ta,t->ti',B,sig,w)
            if tangent:
                be=1-3*s.G*dp/np.maximum(q,1e-9); H=Hp(p0+dp); Dep=np.broadcast_to(s.D,(len(q),6,6)).copy(); iv=np.diag([1,1,1,.5,.5,.5])@np.eye(6); Pd=iv.copy(); Pd[:3,:3]-=1/3.
                Dep-=(y*(1-be)*2*s.G)[:,None,None]*Pd; n2=N/1.5*1.5; c=y*(2*s.G)*(1/(1+H/(3*s.G))-(1-be))*(2/3.)
                Dep-=c[:,None,None]*np.einsum('ti,tj->tij',N,N); K+=np.einsum('tai,tab,tbj,t->tij',B,Dep,B,w,optimize=True)
        R=np.zeros(s.n); np.add.at(R,s.dof.ravel(),f.ravel()); return R,(sp.csr_matrix((K.ravel(),(s.I,s.J)),shape=(s.n,s.n)) if tangent else None)
    def commit(s): 
        for g,(e,p,_) in enumerate(s.new): s.ep[g]=e; s.p[g]=p
def run(x,con,EL,car,Tm,F,G,g0,act,pf,Ktie,steps,log=print,first=None,Fp=0.):
    """returns history of (load factor,u). F full load; g0 interference"""
    Ke=pfe.assemble(x,[(q,*EL[k]) for k,q in con.items() if k!=car]); Ke=Ke+Ktie if Ktie is not None else Ke; P=Pl(x,con[car],*EL[car]); GT=(G@Tm).tocsr(); v=np.zeros(Tm.shape[1]) if first is None else first; S=pfe.Solver(); out=[]
    for lf in steps:
        t0=time.time()
        for it in range(40):
            u=Tm@v; Ri,Kp=P.upd(u); gap=GT@v-g0; act=(gap<0) if (it or out) else act; Ga=GT[np.where(act)[0]]; r=Tm.T@((Fp+lf*(F-Fp)).ravel()-Ri-Ke@u)-pf*(Ga.T@gap[act]); n=np.abs(r).max(); ref=np.abs(F).max()+1
            if n<1e-3*ref and it>0: break
            K=(Tm.T@(Ke+Kp)@Tm)+pf*(Ga.T@Ga); v=v+S(K.tocsr(),r)
        P.commit(); out.append((lf,(Tm@v).reshape(-1,3).copy(),max(p.max() for _,p,_ in P.new))); log('  load factor %.2f: %d iterations, residual %.2g N, max plastic strain %.4f, volume over 0.2 %%: %.3f mm3, %.0fs'%(lf,it,n,out[-1][2],sum(((P.p[g]>.002)*P.BB[g][1]/24).sum() for g in range(4)),time.time()-t0),flush=True)
        if it==39: log('  NOT CONVERGED'); break
    return out,P,v,act
