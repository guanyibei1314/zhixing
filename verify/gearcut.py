"""Can the gear be cut and ground? Room between the end of the teeth that are needed and the next shoulder, against the tool's run-out.
Geometry only: tool of Ø D at full depth, axis square to the part; run-out = sqrt((D/2)^2 - max(0, a - Rs)^2), a = root radius + D/2, Rs = shoulder radius."""
import sys,json
from math import sqrt,hypot
from measure import Model,ray,bb
def runout(D,rf,Rs): a=rf+D/2; h=max(0,a-Rs); return 0. if h>=D/2 else sqrt((D/2)**2-h*h)
def go(M):
    out=[]
    def sun(n,part,rf,ra,need,side):
        # nearest solid beyond the teeth end on the shoulder side, measured on rays outside the tip circle
        best=None
        for r in (ra+.4,ra+1.5,ra+3,ra+6,ra+10):
            iv=ray(part,r,33)
            for p,q in iv:
                e=q if side<0 else p; gap=(need-e) if side<0 else (e-need)
                if gap>-.05 and (best is None or gap<best[0]): best=(round(gap,2),r)
        Rs=max([r for r in [ra+.05*i for i in range(1,400)] if ray(part,r,33)] or [0]) if best else 0
        if best is None: out.append((n,'两端敞开，可滚齿、可磨','PASS')); return
        t=[(D,round(runout(D,rf,Rs),1)) for D in(16,20,25,32)]; ok=[D for D,x in t if x<=best[0]]
        out.append((n,f'离台肩 {best[0]} mm（台肩 r{Rs:.1f}）；Ø16/20/25/32 刀具需 '+'/'.join(str(x) for D,x in t),'PASS' if 20 in ok else 'FAIL 滚齿和砂轮都不行'+('，插齿可行' if best[0]>=3 else '，插齿也没有退刀位')))
    S=(M.all('一级太阳轮轴') or M.all('一级太阳轮') or [None])[0]
    p1=bb(M.get('一级行星轮'))
    sun('一级太阳轮',S or M.get('转子轴与一级太阳轮'),3.825,4.94,p1[0],-1)
    p2=bb(M.get('二级行星轮')); sun('二级太阳轮',M.get('一级行星架与二级太阳轮'),6.12,7.885,p2[0],-1)
    return out
if __name__=='__main__':
    for r in go(Model(sys.argv[1])): print(*r,sep=' | ')
