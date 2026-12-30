"""Own C3D10 linear elastic solver (numpy assembly, 4-point Gauss, MKL PARDISO), independent of CalculiX; used for active-set contact."""
import numpy as np,scipy.sparse as sp,time
from pypardiso import PyPardisoSolver
GP=.1381966011250105;GQ=.5854101966249685
ED=[(0,1),(1,2),(0,2),(0,3),(1,3),(2,3)]; DL=np.array([[-1,-1,-1],[1,0,0],[0,1,0],[0,0,1.]])
def N_(l): return np.array([l[i]*(2*l[i]-1) for i in range(4)]+[4*l[a]*l[b] for a,b in ED])
def dN_(l): return np.vstack([(4*l[i]-1)*DL[i] for i in range(4)]+[4*(l[a]*DL[b]+l[b]*DL[a]) for a,b in ED])
LG=[tuple(GQ if i==j else GP for j in range(4)) for i in range(4)]
def Dm(E,nu):
    c=E/(1+nu)/(1-2*nu); D=np.zeros((6,6)); D[:3,:3]=c*nu; D[range(3),range(3)]=c*(1-nu); D[range(3,6),range(3,6)]=c*(1-2*nu)/2; return D
def Bmat(X,l):
    dN=dN_(l); J=np.einsum('ik,tij->tkj',dN,X); det=np.linalg.det(J); g=np.einsum('tjk,ik->tij',np.linalg.inv(J),dN); n=len(X); B=np.zeros((n,6,30)); x,y,z=g[...,0],g[...,1],g[...,2]
    B[:,0,0::3]=x;B[:,1,1::3]=y;B[:,2,2::3]=z;B[:,3,0::3]=y;B[:,3,1::3]=x;B[:,4,1::3]=z;B[:,4,2::3]=y;B[:,5,0::3]=z;B[:,5,2::3]=x; return B,det
def assemble(x,parts):
    """parts: list of (conn index arrays 0-based n x10, E, nu)"""
    n=len(x)*3; tot=sp.csr_matrix((n,n))
    for q,E,nu in parts:
        D=Dm(E,nu)
        for k0 in range(0,len(q),10000):
            c=q[k0:k0+10000]; K=np.zeros((len(c),30,30))
            for l in LG: B,d=Bmat(x[c],l); DB=np.einsum('ab,tbj->taj',D,B); K+=np.einsum('tai,taj,t->tij',B,DB,d/24,optimize=True)
            dof=(c[:,:,None]*3+np.arange(3)).reshape(len(c),30).astype(np.int32); tot=tot+sp.csr_matrix((K.ravel(),(np.repeat(dof,30,1).ravel(),np.tile(dof,(1,30)).ravel())),shape=(n,n))
    return tot
_M=np.array([[l[j] for j in range(4)] for l in LG]); _Mi=np.linalg.inv(_M)
_LN=np.vstack([np.eye(4)]+[[(np.eye(4)[a]+np.eye(4)[b])/2] for a,b in ED])
def nodal_stress(x,q,u,E,nu):
    D=Dm(E,nu); s=np.stack([np.einsum('ab,tbj,tj->ta',D,Bmat(x[q],l)[0],u[q].reshape(len(q),30)) for l in LG],1); sn=np.einsum('nk,kg,tga->tna',_LN,_Mi,s)
    S=np.zeros((len(x),6)); c=np.zeros(len(x)); np.add.at(S,q.ravel(),sn.reshape(-1,6)); np.add.at(c,q.ravel(),1); k=c>0; S[k]/=c[k,None]; return S,k   # xx yy zz xy yz zx
class Solver:
    def __init__(s): s.p=PyPardisoSolver(mtype=2)
    def __call__(s,K,f):
        K=sp.triu(K,format='csr'); K.sort_indices(); s.p.factorize(K); r=s.p.solve(K,f); s.p.free_memory(everything=True); return r
