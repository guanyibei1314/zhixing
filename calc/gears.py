"""Spur gear rating, ISO 6336 method B geometry (ISO 53 profile A basic rack), hand-coded from the published formulas."""
from math import *
inv=lambda a:tan(a)-a
def ainv(v):
    a=.5
    for _ in range(60): a-= (tan(a)-a-v)/(tan(a)**2)
    return a
AL=radians(20)
def YFS(z,x,m,eps,haP=1.,hfP=1.25,rfP=.38,xE=None):
    x=x if xE is None else xE
    E=(pi/4*m-hfP*m*tan(AL)-(1-sin(AL))*rfP*m/cos(AL)); G=(rfP-hfP+x); H=2/z*(pi/2-E/m)-pi/3
    th=pi/6
    for _ in range(100): th=2*G/z*tan(th)-H
    sF=z*sin(pi/3-th)+sqrt(3)*(G/cos(th)-rfP); rF=rfP+2*G**2/(cos(th)*(z*cos(th)**2-2*G))
    d=z*m; db=d*cos(AL); da=d+2*m*(haP+x); pbt=pi*m*cos(AL)
    den=2*sqrt((sqrt((da/2)**2-(db/2)**2)-pi*d*cos(AL)*cos(AL)/z*(eps-1))**2+(db/2)**2)  # HPSTC
    ae=acos(db/den); ge=(pi/2+2*x*tan(AL))/z+inv(AL)-inv(ae); aFe=ae-ge
    hF=.5*((cos(ge)-sin(ge)*tan(aFe))*den/m-z*cos(pi/3-th)-(G/cos(th)-rfP))
    YF=6*hF*cos(aFe)/(sF**2*cos(AL)); L=sF/hF; qs=sF/(2*rF); YS=(1.2+.13*L)*qs**(1/(1.21+2.3/L))
    return YF,YS
def pair(z1,z2,x1,x2,m,b,Ft,internal=False,K=1.):
    s=-1 if internal else 1
    aw=ainv(inv(AL)+2*tan(AL)*(x1+s*x2)/(z1+s*z2)); a=m*(z1+s*z2)/2*cos(AL)/cos(aw); a=abs(a)
    db1,db2=z1*m*cos(AL),z2*m*cos(AL); da1=m*(z1+2+2*x1); 
    if internal: da2=m*(z2-2+2*x2)
    else: da2=m*(z2+2+2*x2)
    g=sqrt(da1**2-db1**2)/2+s*sqrt(max(da2**2-db2**2,0))/2-s*a*sin(aw) if not internal else sqrt(da1**2-db1**2)/2-sqrt(da2**2-db2**2)/2+a*sin(aw)
    eps=g/(pi*m*cos(AL)); u=z2/z1*(s)
    ZH=sqrt(2*cos(aw)/(cos(AL)**2*sin(aw))); ZE=189.8; Ze=sqrt((4-eps)/3)
    d1=z1*m; sH=ZH*ZE*Ze*sqrt(Ft*K/(d1*b)*(u+1)/u)
    o=dict(a=a,aw=degrees(aw),eps=eps,sH=sH)
    if not internal:
        Yf1,Ys1=YFS(z1,x1,m,eps); Yf2,Ys2=YFS(z2,x2,m,eps); q=Ft*K/(b*m); o.update(sF1=q*Yf1*Ys1,sF2=q*Yf2*Ys2,Y1=(round(Yf1,2),round(Ys1,2)),Y2=(round(Yf2,2),round(Ys2,2)))
    # contact at sun single-pair point B (ZB)
    try:
        A=sqrt(da1**2/db1**2-1)-2*pi/z1; B=sqrt(da2**2/db2**2-1)-(eps-1)*2*pi/z2
        if not internal: o['ZB']=max(1,tan(aw)/sqrt(A*B)); o['sH']*=o['ZB']
    except Exception: pass
    return o
if __name__=='__main__':
    # check against a known case: z=19/.. printed only
    Kg,Kb,Kv=1.25,1.25,1.05
    for nm,zs,zp,zr,m,xs,xp,b,n,i_other in(('s2 17/31/79',17,31,79,.8,.3,0.,12,4,1),('s2 19/31/81',19,31,81,.8,.3,0,12,4,1),('s2 21/30/81x3',21,30,81,.8,.3,0,12,3,1),('s1 17/27/71',17,27,71,.5,.3,0,7,4,5.4),('s1 19/27/73',19,27,73,.5,.3,0,7,4,5.4)):
        i=1+zr/zs; T=140/i/i_other; Ft=T*2000/(n*zs*m)
        o=pair(zs,zp,xs,xp,m,b,Ft,K=Kg*Kb*Kv); xr=0
        print(nm,'i=%.4f assembly %.2f Tsun=%.1f Ft/planet=%.0f'%(i,(zs+zr)/n,T,Ft),{k:(round(v,3) if isinstance(v,float) else v) for k,v in o.items()})
