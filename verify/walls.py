"""Thinnest wall of every made part: rays from ~3000 surface points into the solid; the wall counts when the far face looks back (dot < -0.7)."""
import sys,json,math,re
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
from OCP.BRepGProp import BRepGProp_Face
from OCP.gp import gp_Vec
from measure import Model,base
MADE='机壳 后盖 后隔板与轴承座 前壳 一级齿圈 二级齿圈 隔环 输出架与小腿法兰 后支撑环 轴承压环 二级行星销 一级行星架与二级太阳轮 一级行星销 二级行星轮 一级行星轮 转子轴与一级太阳轮 转子辐板 转子轭 转子一体件 磁环托架 电源线压线块'.split()
def normal(face,u,v):
    p=gp_Pnt(); n=gp_Vec(); BRepGProp_Face(face).Normal(u,v,p,n); return n
def walls(s,n=3000,limit=1.2):
    V,T=s.tessellate(.05,.3); pts=[]
    tri=[(V[a],V[b],V[c]) for a,b,c in T]
    A=[((b-a).cross(c-a)).Length/2 for a,b,c in tri]; tot=sum(A)
    for (a,b,c),ar in zip(tri,A):
        if ar<1e-5: continue
        N=(b-a).cross(c-a).normalized(); k=max(1,min(12,int(ar/tot*n)))
        for i in range(k):
            w=[(1,1,1),(4,1,1),(1,4,1),(1,1,4),(2,2,.5),(.5,2,2),(2,.5,2),(8,1,1),(1,8,1),(1,1,8),(3,3,1),(1,3,3)][i]; q=sum(w)
            pts.append((a*(w[0]/q)+b*(w[1]/q)+c*(w[2]/q),N))
    if len(pts)>9000: pts=pts[::math.ceil(len(pts)/9000)]
    I=IntCurvesFace_ShapeIntersector(); I.Load(s.wrapped,1e-6); out=[]
    for P,N in pts:
        I.PerformNearest(gp_Lin(gp_Pnt(P.x,P.y,P.z),gp_Dir(-N.x,-N.y,-N.z)),5e-3,limit)
        if I.NbPnt()<1: continue
        m=normal(I.Face(1),I.UParameter(1),I.VParameter(1))
        if m.Magnitude()<1e-9: continue
        if (m.X()*N.x+m.Y()*N.y+m.Z()*N.z)/m.Magnitude()<-.7: out.append((round(I.WParameter(1),3),round(math.hypot(P.x,P.y),2),round(math.degrees(math.atan2(P.y,P.x)),1),round(P.z,2)))
    return sorted(out)
if __name__=='__main__':
    M=Model(sys.argv[1]); res={}; only=sys.argv[3:] or MADE
    for n in only:
        if not M.all(n): continue
        w=walls(M.get(n)); 
        # keep the thinnest hit of each region (r within 1, s within 3)
        reg=[]
        for t in w:
            if all(abs(t[1]-q[1])>1.2 or abs(t[3]-q[3])>4 for q in reg): reg.append(t)
            if len(reg)>=6: break
        res[n]=reg; print(n,'  '.join(f'{t[0]:.2f}@r{t[1]:.1f}/{t[2]:.0f}°/s{t[3]:.1f}' for t in reg),flush=True)
    json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False)
