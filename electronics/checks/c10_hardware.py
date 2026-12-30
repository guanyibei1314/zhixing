"""copper of another net under screw heads / washers, cover pads and bosses at worst tolerance"""
from common import *
b=load(BRD); fails=[]
from shapely.geometry import Polygon,Point,box
from shapely.affinity import rotate
wr=2.5+.2+.075+.2   # ISO 7092 washer Ø5.0 /2 + play in Ø2.9 hole + hole position 0.075 + housing 0.2
info=[]
def allcopper(ly):
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(ly):
                for q in pts(polyof(p,ly)): yield p.GetNetname(),f.GetReference(),Polygon(q)
    for t in b.GetTracks():
        if t.IsOnLayer(ly):
            if t.GetClass()=='PCB_VIA': yield t.GetNetname(),'via',Point(xy(t.GetPosition())).buffer(ToMM(t.GetWidth(ly))/2)
            else:
                from shapely.geometry import LineString
                yield t.GetNetname(),'track',LineString([xy(t.GetStart()),xy(t.GetEnd())]).buffer(ToMM(t.GetWidth())/2)
for ly in (pcbnew.F_Cu,pcbnew.B_Cu):
    cu=list(allcopper(ly))
    for f in b.GetFootprints():
        if f.GetReference()[0]!='H': continue
        c=Point(xy(f.GetPosition())); m=1e9
        for n,r,g in cu:
            if n!='GND' and n: m=min(m,g.distance(c))
        info.append((f.GetReference(),b.GetLayerName(ly),round(m,2)))
        if m<wr: fails.append('%s %s foreign copper %.2f from centre, washer reaches %.2f'%(f.GetReference(),b.GetLayerName(ly),m,wr))
# ring magnet and shaft magnet (motor side): nothing taller than 0.6 mm in r 8..12
for f in b.GetFootprints():
    if f.IsFlipped() and f.GetReference()[:2] not in('TP',):
        for p in f.Pads():
            r=math.hypot(*xy(p.GetPosition()))
            if 8<r<12: fails.append('%s inside magnet ring keep-out r=%.1f'%(f.GetReference(),r)); break
end('c10_hardware',fails,'washer r %.2f; nearest foreign copper %s'%(wr,min(i[2] for i in info)))
