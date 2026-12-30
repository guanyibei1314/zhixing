"""Running clearance at EVERY angle: each body is swept around the main axis into its (r,s) half-plane outline, and outlines that turn relative to each other are compared."""
import sys,json,numpy as np
from scipy.spatial import cKDTree
from measure import Model,base
G=dict(F='机壳 后盖 后隔板与轴承座 前壳 定子铁心 绕组线圈 一级齿圈 二级齿圈 隔环 驱动控制板 内六角圆柱头螺钉 绕组测温头 机壳侧绝缘膜 后隔板侧绝缘膜'.split(),
 R='转子轴与一级太阳轮 一级太阳轮轴 转子辐板 转子轭 转子一体件 磁钢 磁钢绑扎带 磁环托架 转子编码磁环'.split(),
 C='一级行星架与二级太阳轮 一级行星销 一级行星轮'.split(), O='输出架与小腿法兰 后支撑环 轴承压环 输出编码轴 输出编码磁片 二级行星销 二级行星轮'.split())
MESH=[{'一级齿圈','一级行星轮'},{'二级齿圈','二级行星轮'},{'一级行星轮','转子轴与一级太阳轮'},{'一级行星轮','一级太阳轮轴'},{'二级行星轮','一级行星架与二级太阳轮'}]
def pts(s,h=.12):
    V,T=s.tessellate(.03,.2); V=np.array([(v.x,v.y,v.z) for v in V]); T=np.array(T); out=[]
    A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; L=np.maximum(np.maximum(np.linalg.norm(B-A,axis=1),np.linalg.norm(C-A,axis=1)),np.linalg.norm(C-B,axis=1))
    for a,b,c,l in zip(A,B,C,L):
        n=min(200,int(np.ceil(l/h)))
        # r-s image only needs edges plus coarse fill
        t=np.linspace(0,1,n+1)[:,None]; out+= [a+(b-a)*t,b+(c-b)*t,c+(a-c)*t]
    P=np.concatenate(out); Q=np.c_[np.hypot(P[:,0],P[:,1]),P[:,2]]; return np.unique(np.round(Q,2),axis=0)
def go(M):
    prof={}
    for g,ns in G.items():
        for n in ns:
            x=M.all(n)
            if x: prof[n]=(g,pts(x[0]))
    for x in M.all('沉头螺钉')+M.all('低头螺钉'):
        z=x.BoundingBox().zmin; n='螺钉@%.0f'%z; prof.setdefault(n,('O' if z>60 else 'F',pts(x)))
    res=[]; K=list(prof)
    T={k:cKDTree(v[1]) for k,v in prof.items()}
    for i,a in enumerate(K):
        for b in K[i+1:]:
            if prof[a][0]==prof[b][0] or {a,b} in MESH: continue
            d,j=T[a].query(prof[b][1]); k=d.argmin()
            if d[k]<1.3: res.append((round(float(d[k]),2),a,b,tuple(prof[b][1][k])))
    return sorted(res)
if __name__=='__main__':
    r=go(Model(sys.argv[1])); json.dump(r,open(sys.argv[2],'w'),ensure_ascii=False)
    for d,a,b,p in r: print(f'{d:5.2f} {a} – {b}  r{p[0]:.1f} s{p[1]:.1f}')
