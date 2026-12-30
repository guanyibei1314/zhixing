from gears import *
import json
Kg,Kb,Kv=1.25,1.25,1.05
def ZNT(N): return 1.6 if N<=1e5 else (1.6*(1e5/N)**(log(1.6)/log(5e7/1e5)) if N<5e7 else 1.0)
def YNT(N): return 2.5 if N<=1e3 else (2.5*(1e3/N)**(log(2.5)/log(3e6/1e3)) if N<3e6 else 1.0)
def stage(m,zs,zp,zr,b,a,xs,n,T,Kg=Kg):
    aw=acos((zs+zp)*m/2*cos(AL)/a); sx=(inv(aw)-inv(AL))*(zs+zp)/2/tan(AL); xp=sx-xs
    awr=acos((zr-zp)*m/2*cos(AL)/a); xr=xp+(inv(awr)-inv(AL))*(zr-zp)/2/tan(AL)
    Ft=T*2000/(n*zs*m); o=pair(zs,zp,xs,xp,m,b,Ft,K=1.); oi=pair(zp,zr,xp,xr,m,b,Ft,internal=True,K=1.)
    K=Kg*Kb*Kv; dy=(o['a']-(zs+zp)*m/2)/m
    das=zs*m+2*m*(1+xs); dap=zp*m+2*m*(1+xp); dar=zr*m-2*m*(1-xr); 
    # tip shortening for 0.25m bottom clearance
    kk=sx-dy
    return dict(xs=xs,xp=xp,xr=xr,a=a,da_s=das-2*kk*m,da_p=dap-2*kk*m,da_r=dar,df_s=zs*m-2*m*(1.25-xs),df_p=zp*m-2*m*(1.25-xp),df_r=zr*m+2*m*(1.25+xr),gap_planets=2*a*sin(pi/n)-(dap-2*kk*m),Ft=Ft,eps=o['eps'],epsr=oi['eps'],sH=o['sH']*sqrt(K),sHr=oi['sH']*sqrt(K),sF1=o['sF1']*K,sF2=o['sF2']*K,Y=(o['Y1'],o['Y2']))
i1=1+75/17;i2=1+79/17
if __name__=='__main__':
    print(i1,i2,i1*i2)
    for a in(19.4,19.45,19.5,19.6,19.7):
        for xs in(.3,.4,.5):
            r=stage(.8,17,31,79,11,a,xs,4,140/i2); print(a,xs,{k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items() if k in('xp','xr','sH','sHr','sF1','sF2','gap_planets','df_r','eps')})
    for a in(11.6,11.65,11.7,11.8):
        for xs in(.3,.4): r=stage(.5,17,29,75,6.5,a,xs,4,140/i1/i2/.97); print('s1',a,xs,{k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items() if k in('xp','xr','sH','sHr','sF1','sF2','gap_planets','df_r','eps','Ft')})
