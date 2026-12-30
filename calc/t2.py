import os; os.environ["OMP_NUM_THREADS"]="1"
from fe import *; import time
m=Motor(); m.mesh(0.01); n=len(m.xy)
I=np.repeat(m.T,3,1).ravel(); J=np.tile(m.T,(1,3)).ravel(); GG=(m.gx[:,:,None]*m.gx[:,None,:]+m.gy[:,:,None]*m.gy[:,None,:])*m.area[:,None,None]
f=np.setdiff1d(np.arange(n),np.r_[m.bnd,m.bni]); K=sp.csr_matrix((GG.ravel(),(I,J)),shape=(n,n))[f][:,f].tocsc(); b=np.ones(len(f))
for o in('MMD_AT_PLUS_A','COLAMD'):
    t=time.time(); lu=sl.splu(K,permc_spec=o,options=dict(SymmetricMode=True),diag_pivot_thresh=0.01); x=lu.solve(b); print(o,time.time()-t)
try:
    import pypardiso; t=time.time(); pypardiso.spsolve(K.tocsr(),b); print('pardiso',time.time()-t)
except Exception as e: print(e)
