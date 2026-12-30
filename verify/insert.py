"""Straight way in for every assembled part: move it back out along its assembly direction and measure solid overlap with the parts already there."""
import sys,json
import cadquery as cq
from measure import Model,base
STEP=(.3,.8,1.6,2.6,4,6,9,13,18,25)
def seq(M):
    zb=lambda f:(lambda bb:f(bb)); S='沉头螺钉'; csk=lambda lo,hi:M.all('沉头螺钉',lambda b:lo<b.zmin<hi)+M.all('低头螺钉',lambda b:lo<b.zmin<hi)
    g=lambda n,f=None:M.all(n,f)
    fh,h,b=g('前壳'),g('机壳'),g('后隔板与轴承座')
    hub=g('转子一体件') or g('转子辐板')+g('转子轭')
    return [('定子进机壳',g('定子铁心'),-1,h),('一级齿圈进机壳',g('一级齿圈'),-1,h+g('定子铁心')),('6706 进机壳',g('深沟球轴承',lambda b:b.zmin>30),1,h),
     ('RA5008 进前壳',g('交叉滚子轴承 RA5008'),-1,fh),('隔环进前壳',g('隔环'),-1,fh),('二级齿圈进前壳',g('二级齿圈'),-1,fh),('齿圈销进前壳',g('圆柱销',lambda b:b.zmin>41)[:1],-1,fh+g('二级齿圈')),
     ('输出架进轴承',g('输出架与小腿法兰'),-1,fh+g('隔环')+g('交叉滚子轴承 RA5008')),('压环装上',g('轴承压环'),1,fh+g('输出架与小腿法兰')),('行星销进输出架',g('二级行星销')[:1],-1,g('输出架与小腿法兰')),
     ('后支撑环套销',g('后支撑环'),-1,g('二级行星销')+g('二级行星轮')+fh),('机壳合前壳',h,-1,fh+g('二级齿圈')+g('圆柱销',lambda b:b.zmin>41)[:1]+g('后支撑环')),
     ('后转子轴承',g('深沟球轴承',lambda b:b.zmin<12),-1,b),('前转子轴承',g('深沟球轴承',lambda b:15<b.zmin<20),1,b),('转子轴穿轴承',g('转子轴与一级太阳轮')+hub,1,b+g('深沟球轴承',lambda b:b.zmin<20)),
     ('转子进定子',hub+g('磁钢')[:3]+g('磁钢绑扎带'),-1,g('定子铁心')+g('一级齿圈')+g('绕组线圈')[:3]),('后隔板合机壳',b,-1,h+g('定子铁心')+g('绕组线圈')),('磁环托架',g('磁环托架')+g('转子编码磁环'),-1,b+g('转子轴与一级太阳轮')),
     ('输出磁片',g('输出编码磁片'),-1,g('磁环托架')+g('转子轴与一级太阳轮')),('控制板',g('驱动控制板'),-1,b+g('磁环托架')+g('输出编码磁片')),('后盖',g('后盖'),-1,b+g('驱动控制板')+g('CAN FD 插座 JST GH 4 针')+g('母线电容')),
     ('前壳螺钉',g('内六角圆柱头螺钉')[:1],1,fh+g('二级齿圈'))]
def check(M,only=None):
    out={}
    for n,parts,d,rec in seq(M):
        if only and n not in only: continue
        if not parts: out[n]='缺零件'; continue
        def ov(t):
            v=0
            for p in parts:
                q=p.moved(cq.Location(cq.Vector(0,0,d*t))); bq=q.BoundingBox()
                for r in rec:
                    br=r.BoundingBox()
                    if br.zmin>bq.zmax or br.zmax<bq.zmin or br.xmin>bq.xmax or br.xmax<bq.xmin or br.ymin>bq.ymax or br.ymax<bq.ymin: continue
                    try: v+=q.intersect(r).Volume()
                    except Exception: pass
            return v
        z=ov(0); w=max(((ov(t),t) for t in STEP)); out[n]=(round(z,2),round(w[0],2),w[1])
        print('%-5s %-10s 装到位重叠 %.2f mm3，途中最大 %.2f mm3（退出 %.1f mm 处）'%('FAIL' if w[0]>z+.6 and w[0]>.6 else 'PASS',n,z,w[0],w[1]),flush=True)
    return out
if __name__=='__main__':
    M=Model(sys.argv[1]); json.dump(check(M),open(sys.argv[2],'w'),ensure_ascii=False)
