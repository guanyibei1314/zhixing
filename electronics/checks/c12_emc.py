"""edge ground stitching, ground via near signal layer changes, reference plane under signals"""
from common import *
b=load(BRD); fails=[]
G=[xy(v.GetPosition()) for v in b.GetTracks() if v.GetClass()=='PCB_VIA' and v.GetNetname()=='GND']+[xy(p.GetPosition()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()=='GND' and p.GetDrillSize().x>0]
a=sorted(math.degrees(math.atan2(y,x))%360 for x,y in G if math.hypot(x,y)>31)
gap=max([(a[(i+1)%len(a)]-a[i])%360 for i in range(len(a))]) if len(a)>1 else 360
arc=gap*math.pi/180*36
if arc>15: fails.append('edge stretch without a ground via %.1f mm'%arc)
FAST=('SPI1','ENC','CAN','PH_','GH','GL','SO','SN','SP','OSC','BUCK','IN')
w=0;W=''
for v in b.GetTracks():
    if v.GetClass()=='PCB_VIA' and v.GetNetname().split('/')[-1].startswith(FAST):
        x,y=xy(v.GetPosition()); d=min(math.hypot(x-p,y-q) for p,q in G)
        if d>w: w,W=d,v.GetNetname()
        if d>5: fails.append('%s changes layer %.1f mm from a ground via'%(v.GetNetname(),d))
for nm in ('In1.Cu','In4.Cu'):
    for t in b.GetTracks():
        if t.GetClass()!='PCB_VIA' and b.GetLayerName(t.GetLayer())==nm: fails.append('track %s cuts ground plane %s'%(t.GetNetname(),nm))
end('c12_emc',fails,'longest edge stretch %.1f mm; worst layer change %.1f mm (%s)'%(arc,w,W))
