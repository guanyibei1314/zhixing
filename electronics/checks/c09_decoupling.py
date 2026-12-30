"""distance supply pin -> capacitor -> ground via; longest first"""
from common import *
b=load(BRD); fails=[]
T=[('U1','5','C27',3),('U1','7','C23',3),('U1','4','C24',3),('U1','2','C25',3),('U1','40','C26',4),('U1','26','C30',3),('U1','43','C33',3),('U1','44','C31',4),('U1','45','C32',3),
('U3','23','C38',3),('U3','35','C39',3),('U3','48','C37',3),('U3','1','C40',4),('U3','21','C41',4),('U3','20','C42',3),('U6','3','C52',3),('U6','5','C53',3),('U2','1','C35',4),('U2','5','C36',4),('U4','14','C47',9),('U4','13','C48',9),('U5','14','C50',9),('U5','13','C51',9)]
rows=[]
for u,pin,c,lim in T:
    fu=b.FindFootprintByReference(u); fc=b.FindFootprintByReference(c); pu=[p for p in fu.Pads() if p.GetNumber()==pin][0]; net=pu.GetNetname()
    a=[p for p in fc.Pads() if p.GetNetname()==net]; g=[p for p in fc.Pads() if p.GetNetname()!=net]
    if not a: fails.append('%s.%s not on %s'%(u,pin,c)); continue
    d=math.hypot(*(ToMM(v) for v in (a[0].GetPosition()-pu.GetPosition()))); gv=min(math.hypot(*(ToMM(v) for v in (t.GetPosition()-g[0].GetPosition()))) for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND')
    rows.append((round(d,2),round(gv,2),u+'.'+pin,net,c))
    if d>lim: fails.append('%s.%s to %s %.2f mm > %.1f'%(u,pin,c,d,lim))
rows.sort(reverse=True)
for r in rows: print('  ',r)
end('c09_decoupling',fails)
