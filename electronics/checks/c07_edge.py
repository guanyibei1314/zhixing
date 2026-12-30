"""parts within 2.5 mm of the board edge; ceramic capacitors there must lie along the edge"""
from common import *
b=load(BRD); R=36; ALLOW=json.load(open('edge_allow.json')) if os.path.exists('edge_allow.json') else {}
fails=[]; L=[]
for f in b.GetFootprints():
    r=f.GetReference(); rr=0
    for g in f.GraphicalItems():
        if g.GetLayer() in (pcbnew.F_Fab,pcbnew.B_Fab) and g.GetClass()=='PCB_SHAPE':
            bb=g.GetBoundingBox()
            for x in (bb.GetLeft(),bb.GetRight()):
                for y in (bb.GetTop(),bb.GetBottom()): rr=max(rr,math.hypot(*xy(VECTOR2I(x,y))))
    for p in f.Pads():
        for q in pts(polyof(p,b.GetLayerID('F.Cu') if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)): rr=max(rr,max(math.hypot(*a) for a in q))
    if r[0]=='H' or r[:2]=='TP': continue
    if R-rr<2.5:
        x,y=xy(f.GetPosition()); a=math.radians(f.GetOrientationDegrees()); tang=abs(math.cos(a)*x-math.sin(a)*y)/math.hypot(x,y)
        L.append((round(R-rr,2),r)); 
        if r[0]=='C' and tang>.6: fails.append('%s ceramic across the edge, %.2f mm'%(r,R-rr))
        elif r not in ALLOW: fails.append('%s %.2f mm from edge, no reason given'%(r,R-rr))
end('c07_edge',fails,str(sorted(L)))
