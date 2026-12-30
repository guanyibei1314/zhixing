"""Least gap between bodies that turn at different speeds, and tooth/thin-wall distances, on the exported solids."""
import sys,json,itertools
from load import load
L=load(sys.argv[1]); 
import re
def base(n): return re.sub(r'\.\d+$','',n)
grp={'机壳':'F','后盖':'F','后隔板与轴承座':'F','前壳':'F','定子铁心':'F','绕组线圈':'F','一级齿圈':'F','二级齿圈':'F','隔环':'F','驱动控制板':'F','内六角圆柱头螺钉':'F','轴承压环':'O','输出架与小腿法兰':'O','后支撑环':'O','输出编码轴':'O','输出编码磁片':'O','二级行星销':'O','一级行星架与二级太阳轮':'C','一级行星销':'C','二级行星轮':'P2','一级行星轮':'P1','转子轴与一级太阳轮':'R','转子辐板':'R','转子轭':'R','磁钢':'R','磁钢绑扎带':'R','磁环托架':'R','转子编码磁环':'R'}
B=[(base(b),grp[base(b)],s,s.BoundingBox(tolerance=1e-3)) for a,b,s in L if base(b) in grp]
# csk screws and dowels: fixed unless on the clamp ring (s>60)
for a,b,s in L:
    if base(b) in('沉头螺钉','圆柱销'):
        bb=s.BoundingBox(tolerance=1e-3); B.append((base(b),'O' if bb.zmin>60 else 'F',s,bb))
res={}
def near(p,q,m=1.2): return all(getattr(p,a+'min')-m<getattr(q,a+'max') and getattr(q,a+'min')-m<getattr(p,a+'max') for a in 'xyz')
seen=set()
GEAR={'一级齿圈','二级齿圈','一级行星轮','二级行星轮','一级行星架与二级太阳轮','转子轴与一级太阳轮','一级太阳轮轴'}
MESH=[{'一级齿圈','一级行星轮'},{'二级齿圈','二级行星轮'},{'一级行星轮','转子轴与一级太阳轮'},{'二级行星轮','一级行星架与二级太阳轮'},{'一级行星轮','一级太阳轮轴'}]
for i,j in itertools.combinations(range(len(B)),2):
    n1,g1,s1,b1=B[i]; n2,g2,s2,b2=B[j]
    if g1==g2 or not near(b1,b2) or {n1,n2} in MESH: continue
    k=tuple(sorted((n1,n2)))
    if res.get(k,(9,0))[1]>=1: continue     # three copies of each pair are enough
    d=s1.distance(s2); m,c=res.get(k,(9,0)); res[k]=(min(m,d),c+1)
for k,(d,c) in sorted(res.items(),key=lambda t:t[1][0]):
    if d<1.2: print(f'{d:6.3f}  {k[0]} – {k[1]}')
json.dump({'|'.join(k):v[0] for k,v in res.items()},open(sys.argv[2],'w'),ensure_ascii=False)
