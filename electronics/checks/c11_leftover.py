"""dangling ends, duplicate / stacked segments, vias on one layer only"""
from common import *
from collections import defaultdict
b=load(BRD); fails=[]
S=[t for t in b.GetTracks() if t.GetClass()!='PCB_VIA']; V=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
pads=[(p,f) for f in b.GetFootprints() for p in f.Pads()]
seen={}
for t in S:
    k=(t.GetLayer(),)+tuple(sorted([(t.GetStart().x,t.GetStart().y),(t.GetEnd().x,t.GetEnd().y)]))
    if k in seen: fails.append('duplicate segment %s at %.2f,%.2f'%((t.GetNetname(),)+xy(t.GetStart())))
    seen[k]=1
    if t.GetLength()<FromMM(.001): fails.append('zero-length %s'%t.GetNetname())
zones=[z for z in b.Zones()]
by=defaultdict(list)
for t in S: by[t.GetNetname()].append(t)
for t in S:
    for e in (t.GetStart(),t.GetEnd()):
        ok=False; ly=t.GetLayer(); n=t.GetNetname(); w=t.GetWidth()//2
        for o in by[n]:
            if o is t or o.m_Uuid.AsString()==t.m_Uuid.AsString(): continue
            if o.GetLayer()==ly and pcbnew.SEG(o.GetStart(),o.GetEnd()).Distance(e)<=o.GetWidth()//2+100: ok=True;break
        ok=ok or any(v.GetNetname()==n and math.hypot(v.GetPosition().x-e.x,v.GetPosition().y-e.y)<=v.GetWidth(pcbnew.F_Cu)/2+100 for v in V)
        ok=ok or any(p.GetNetname()==n and (p.IsOnLayer(ly)) and polyof(p,ly).Collide(e,1000) for p,f in pads if n)
        ok=ok or any(z.GetNetname()==n and z.IsOnLayer(ly) and z.HitTestFilledArea(ly,e) for z in zones)
        if not ok: fails.append('dangling end %s on %s at %.2f,%.2f'%((n,b.GetLayerName(ly))+xy(e)))
for v in V:
    n=v.GetNetname(); L=set(); c=v.GetPosition()
    for o in by[n]:
        if pcbnew.SEG(o.GetStart(),o.GetEnd()).Distance(c)<=v.GetWidth(pcbnew.F_Cu)//2: L.add(o.GetLayer())
    for z in zones:
        if z.GetNetname()==n:
            for ly in z.GetLayerSet().Seq():
                if z.HitTestFilledArea(ly,c,v.GetWidth(pcbnew.F_Cu)//2): L.add(ly)
    for p,f in pads:
        if p.GetNetname()==n:
            for ly in (pcbnew.F_Cu,pcbnew.B_Cu):
                if p.IsOnLayer(ly) and polyof(p,ly).Collide(c,1000): L.add(ly)
    if len(L)<2: fails.append('via to nowhere %s at %.2f,%.2f'%((n,)+xy(c)))
end('c11_leftover',fails,'%d segments, %d vias'%(len(S),len(V)))
