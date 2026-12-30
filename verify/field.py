"""Field at both MA600A sensors over the air-gap range (surface-charge model of the board agent's mag.py, N35/N42 Br range)."""
import sys; sys.argv=['x']; import re,numpy as np
src=open('/home/claude/pcb-3253/mag.py').read().split('mm=1e-3')[0]; exec(src); mm=1e-3
def out(gap,Br=1.2,R=3,t=2.5): # die 0.3 below package top
    d=(gap+.3)*mm; B=ringB(Br,0,R*mm,0,t*mm,np.array([0,0,-d])); return np.hypot(B[0],B[1])
def rot(gap,rs=15,Br=1.2):
    d=(gap+.3)*mm; P=np.array([rs*mm,0,-d]); a=ringB(Br,9*mm,11*mm,0,2*mm,P); b=ringB(Br,9*mm,11*mm,0,2*mm,P,np.pi/2); return abs(a[0]),abs(b[1])
if __name__=='__main__':
    for g in(.6,.8,1.,1.2,1.4,2.): print('gap %.1f output %.0f..%.0f mT'%(g,out(g,1.17),out(g,1.3)),'  rotor radial/tangential at r15: %.1f / %.1f; r13.5: %.1f / %.1f'%(*rot(g-.9 if g<.9 else .1+g-1,15),*rot(.1+g-1,13.5)))
def ringp(Br,Ri,Ro,z0,z1,P,phi,p,n=240,m=24):
    M=Br/mu0; th=(np.arange(n)+.5)*2*np.pi/n; z=z0+(np.arange(m)+.5)*(z1-z0)/m; T,Z=np.meshgrid(th,z); B=np.zeros(3)
    for R,s in((Ro,1),(Ri,-1)):
        X=np.stack([R*np.cos(T),R*np.sin(T),Z],-1); d=P-X; r=np.linalg.norm(d,axis=-1); q=s*M*np.cos(p*T-phi)*R*(2*np.pi/n)*((z1-z0)/m); B+=mu0/(4*np.pi)*(q[...,None]*d/r[...,None]**3).sum((0,1))
    return B*1e3
