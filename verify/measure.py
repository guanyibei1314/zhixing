"""Measure faces, gaps, walls and insertion paths on the exported STEP. Nothing here is read from the spec sheet."""
import sys,json,re,math,os,pickle
import cadquery as cq
from load import load
base=lambda n: re.sub(r'\.\d+$','',n)
class Model:
    def __init__(s,path):
        s.b=[(base(b),x,x.BoundingBox(tolerance=1e-4)) for a,b,x in load(path)]
    def get(s,n,f=None):
        q=[(x,bb) for m,x,bb in s.b if m==n and (f is None or f(bb))]
        if not q: raise KeyError(n)
        return q[0][0]
    def all(s,n,f=None): return [x for m,x,bb in s.b if m==n and (f is None or f(bb))]
def ray(shape,r,deg,a=-5,b=72,off=0.):
    """solid intervals along s at radius r, angle deg (off = tangential offset)"""
    t=math.radians(deg); x=r*math.cos(t)-off*math.sin(t); y=r*math.sin(t)+off*math.cos(t)
    e=cq.Edge.makeLine(cq.Vector(x,y,a),cq.Vector(x,y,b)); c=shape.intersect(e)
    iv=sorted((min(v.Z for v in k.Vertices()),max(v.Z for v in k.Vertices())) for k in c.Edges())
    out=[]
    for p,q in iv:
        if out and p-out[-1][1]<1e-4: out[-1][1]=q
        else: out.append([p,q])
    return [(round(p,3),round(q,3)) for p,q in out]
def radial(shape,s,deg,rmax=45):
    t=math.radians(deg); e=cq.Edge.makeLine(cq.Vector(0,0,s),cq.Vector(rmax*math.cos(t),rmax*math.sin(t),s)); c=shape.intersect(e)
    return sorted((round(min(math.hypot(v.X,v.Y) for v in k.Vertices()),3),round(max(math.hypot(v.X,v.Y) for v in k.Vertices()),3)) for k in c.Edges())
def bb(x): b=x.BoundingBox(tolerance=1e-4); return round(b.zmin,3),round(b.zmax,3)
def measure(M):
    H,B,C,FH=M.get('机壳'),M.get('后隔板与轴承座'),M.get('后盖'),M.get('前壳')
    OC,SR,CR,SP,RA=M.get('输出架与小腿法兰'),M.get('后支撑环'),M.get('轴承压环'),M.get('隔环'),M.get('交叉滚子轴承 RA5008')
    R2,R1,ST=M.get('二级齿圈'),M.get('一级齿圈'),M.get('定子铁心')
    SH,WB,YK,HO=M.get('转子轴与一级太阳轮'),M.get('转子辐板'),M.get('转子轭'),M.get('磁环托架')
    C1,P1,P2,N1=M.get('一级行星架与二级太阳轮'),M.get('一级行星轮'),M.get('二级行星轮'),M.get('一级行星销')
    BD=M.get('驱动控制板'); m={}
    m['cover_back'],_=bb(C); m['cover_post_top']=max(q for p,q in ray(C,33,-38+0,off=0) ) if False else None
    # posts: rear view angles 52,135,225,308 clockwise from top -> try them all in the front-axis frame
    import itertools
    posts=[]
    for d in (38,142,-45,-135): 
        iv=ray(C,33,d,off=2.2); posts.append(iv[-1][1] if iv else None)
    m['cover_post_top']=max(v for v in posts if v is not None)
    m['cover_wall_top']=bb(C)[1]
    m['board']=ray(BD,30,80)[0] if ray(BD,30,80) else None
    bp=[ray(B,33,d,off=2.2) for d in (38,142,-45,-135)]; m['bulkhead_post']=min(i[0][0] for i in bp if i)
    m['rim']=ray(B,39,10)[0]; m['bulkhead_clamp_end']=max(q for p,q in ray(B,36.3,11))
    m['bearing_shoulder']=ray(B,12.5,40)[0]; m['housing_rear']=ray(H,39.6,1)[0][0]
    m['housing_stop']=ray(H,35.5,11)[0][0]; m['housing_front']=ray(H,36,11)[-1][1]; m['spigot_end']=bb(H)[1]
    m['web_rear']=ray(H,30,10)[0][0]; m['seat6706_floor']=ray(H,18,40)[0][1]; m['stator']=bb(ST)
    m['fh_rear']=ray(FH,35.2,11)[0][0]; m['fh_front']=bb(FH)[1]; m['fh_lip']=ray(FH,32,11)[-1]; m['fh_step']=ray(FH,34,11)[0][0]
    m['fh_cbore']=max(q for p,q in ray(FH,36.8,22.5,off=2.0) if q<66)
    m['ring2']=bb(R2); m['spacer']=bb(SP); m['RA']=bb(RA); m['oc_shoulder']=ray(OC,26,45)[0]; m['oc_seat']=ray(OC,23,45)[-1][1]; m['oc_face']=bb(OC)[1]
    m['clamp_ring']=bb(CR); m['oc_pad']=ray(OC,19.5,0,off=7)[0][0]; m['sr_pad']=max(q for p,q in ray(SR,19.5,0,off=7)); m['sr_step']=ray(SR,16,40)[0][0]; m['sr_rear']=bb(SR)[0]
    b=[x for x in M.all('深沟球轴承')]; z=sorted(bb(x) for x in b); m['brg_a'],m['brg_b'],m['brg_c']=z
    m['collar']=ray(WB,9.2,22)[0][0]; m['holder_step']=max(q for p,q in ray(HO,9.2,22)); m['rotor_web']=bb(WB); m['shaft']=bb(SH); m['yoke']=bb(YK); m['magnet']=bb(M.get('磁钢'))
    m['carrier1']=bb(C1); m['c1_disc_front']=ray(C1,14,45+20)[0][1]; m['c1_relief']=ray(C1,3.4,20)[0][0]; m['c1_pad']=bb(C1)[0]; m['pin1']=bb(N1); m['pin1_cap_front']=ray(N1,11.7,0,off=2.7)[0][1]
    # sun 2 tooth start: first s where radius exceeds the neck
    m['sun2']=ray(C1,7.0,0) ; m['planet1']=bb(P1); m['planet2']=bb(P2); m['ring1']=bb(R1); m['ring1_teeth']=ray(R1,19.0,0)[0] if ray(R1,19.0,0) else None
    m['disc']=bb(M.get('输出编码磁片')); m['ringmag']=bb(M.get('转子编码磁环')); m['oshaft']=bb(M.get('输出编码轴'))
    chips=ray(BD,0.1,0); m['out_chip_top']=chips[-1][1]; m['rot_chip_top']=max(max((q for p,q in ray(BD,15,d)),default=0) for d in (90,-90,0,180))
    m['fet']=[bb(x) for n,x,_ in M.b if n.startswith('solid') and 0.5<bb(x)[1]-bb(x)[0]<1][0]
    m['fet_boss']=max((q for p,q in ray(C,25,0) ),default=None); m['coil']=bb(M.get('绕组线圈'))
    sc=lambda n,f=None:[bb(x) for x in M.all(n,f)]
    m['front_screw']=sc('内六角圆柱头螺钉')[0]
    cs=sorted(set(sc('沉头螺钉'))); m['csk']=cs
    # taps: depth interval of the empty bore along the screw axis
    void=lambda sh,r,d: ray(sh,r,d)
    m['front_tap_solid']=void(H,36.8,22.5); m['stator_tap_solid']=void(H,36.9,0); m['cover_tap_solid']=[void(B,33,d) for d in(38,142,-45,-135)][0]; m['clamp_tap_solid']=void(OC,23.45,17); m['ring1_tap_solid']=void(R1,23.5,0)
    m['r_stator_bore']=radial(ST,25,0)[0][0]; m['r_sleeve']=round(M.get('磁钢绑扎带').BoundingBox(tolerance=1e-4).xmax,3); m['r_yoke_in']=radial(YK,30,0)[0][0]; m['r_ring1_out']=radial(R1,30,0)[-1][1]
    m['fh_wall_bearing']=min(radial(FH,61.5,d/4)[0][1]-33 for d in range(0,360,3)); m['fh_wall_gear']=min((lambda q:(q[0][1]-34.6) if q else 0)(radial(FH,50,d)) for d in range(0,90,1))
    return m
def dist(M,pairs):
    out={}
    for a,b in pairs:
        X=M.all(a); Y=M.all(b); out[a+'|'+b]=round(min(x.distance(y) for x in X[:2] for y in Y),3)
    return out
if __name__=='__main__':
    M=Model(sys.argv[1]); m=measure(M)
    for k,v in m.items(): print(k,v)
    json.dump(m,open(sys.argv[2],'w'),ensure_ascii=False)
