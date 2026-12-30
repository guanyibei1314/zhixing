# axisymmetric clamp ring: M2 screws smeared at r=23.45, bearing inner ring under r 25.6..26.7 (0.6 chamfer assumed), 0.15 mm gap to the carrier seat floor further in
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
E,nu=71700.,.33; C=E/((1+nu)*(1-2*nu))*np.array([[1-nu,nu,nu,0],[nu,1-nu,nu,0],[nu,nu,1-nu,0],[0,0,0,(1-2*nu)/2]])
def run(n,P,wall=1.0):
    nr,nz=int(6.1*n),int(1.6*n); r=np.linspace(20.6,26.7,nr+1); z=np.linspace(0,1.6,nz+1); id_=lambda i,j:i*(nz+1)+j; N=(nr+1)*(nz+1); I=[];J=[];V=[]
    R,Z=np.meshgrid(r,z,indexing='ij'); X=np.c_[R.ravel(),Z.ravel()]; g=.5773502692
    els=[(id_(i,j),id_(i+1,j),id_(i+1,j+1),id_(i,j+1)) for i in range(nr) for j in range(nz)]
    def B(e,a,b):
        s=np.array([-1,1,1,-1]);t=np.array([-1,-1,1,1]); Nn=(1+a*s)*(1+b*t)/4; d=np.array([s*(1+b*t)/4,t*(1+a*s)/4]); Jm=d@X[list(e)]; gd=np.linalg.solve(Jm,d); rr=Nn@X[list(e),0]; M=np.zeros((4,8)); M[0,::2]=gd[0]; M[1,1::2]=gd[1]; M[2,::2]=Nn/rr; M[3,::2]=gd[1]; M[3,1::2]=gd[0]; return M,np.linalg.det(Jm)*rr*2*np.pi
    for e in els:
        k=0
        for a in(-g,g):
            for b in(-g,g): m,w=B(e,a,b); k=k+m.T@C@m*w
        d=np.array([[2*q,2*q+1] for q in e]).ravel(); I+=np.repeat(d,8).tolist(); J+=np.tile(d,8).tolist(); V+=k.ravel().tolist()
    K=sp.csc_matrix((V,(I,J)),shape=(2*N,2*N)); f=np.zeros(2*N); q=[id_(i,nz) for i in range(nr+1) if abs(r[i]-23.45)<1.0]; f[[2*a+1 for a in q]]=-P/len(q)
    bot=[id_(i,0) for i in range(nr+1)]; gap=np.where(r>=25.6,0,np.where(r<25.,.15,9.)); act=r>=25.6; kp=5e6
    for _ in range(60):
        D=np.zeros(2*N); g0=np.zeros(2*N); 
        for i in range(nr+1):
            if act[i]: D[2*bot[i]+1]=kp; g0[2*bot[i]+1]=-kp*gap[i]
        U=sl.spsolve(K+sp.diags(D+1e-3),f+g0); w=U[[2*b+1 for b in bot]]; F=np.where(act,kp*(-w-gap),0); new=(-w>gap)
        if (new==act).all(): break
        act=new
    s=0; 
    for e in els:
        m,_=B(e,0,0); S=C@m@U[np.array([[2*q,2*q+1] for q in e]).ravel()]; s=max(s,np.sqrt(.5*((S[0]-S[1])**2+(S[1]-S[2])**2+(S[2]-S[0])**2)+3*S[3]**2))
    return F[r>=25.6].sum(),F[r<25.1].sum(),s
for n in (5,10,20): print('mesh',n,'per mm: force on bearing %.0f N, on carrier floor %.0f N, centroid vM %.0f MPa'%run(n,5547.))
for P in (1000,3000,5547,8000): a=run(10,P); print('  screws %.0f N -> bearing gets %.0f N (%.0f%%); opens at %.0f N·m (R=26)'%(P,a[0],100*a[0]/P,a[0]*26/2e3))
