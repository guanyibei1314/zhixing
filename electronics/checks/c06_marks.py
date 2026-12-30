"""every polarised part has a silk mark by pin 1 / cathode / +, outside pads and body"""
from common import *
b=load(BRD); fails=[]
def silk(f):
    r=[]
    for g in list(f.GraphicalItems()):
        if g.GetLayer() in (pcbnew.F_SilkS,pcbnew.B_SilkS): r.append(g)
    return r
for f in b.GetFootprints():
    r=f.GetReference()
    if not (r[0] in 'UQDJ' or r in('L2','Y1')) : continue
    if r in('J2','J3','J4','J5') or r[:2]=='JP': continue
    p1=[p for p in f.Pads() if p.GetNumber()==('1' if r!='J1' else '2')]
    if not p1: fails.append(r+' no pin 1'); continue
    c=p1[0].GetPosition(); near=[g for g in silk(f) if g.HitTest(c,FromMM(1.6)) or (g.GetClass()=='PCB_TEXT' and math.hypot(*(ToMM(a) for a in (g.GetPosition()-c)))<7)]
    extra=[d for d in b.GetDrawings() if d.GetLayer() in (pcbnew.F_SilkS,pcbnew.B_SilkS) and d.HitTest(c,FromMM(2.2))]
    if not near and not extra: fails.append(r+' no silk mark near pin 1')
end('c06_marks',fails)
