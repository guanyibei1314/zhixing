"""break one thing at a time in a copy and show that the matching check notices"""
import pcbnew,subprocess,json,shutil,math,os
from pcbnew import VECTOR2I,FromMM
SRC='../kicad/knee_drive_routed.kicad_pcb'; P=lambda x,y:VECTOR2I(FromMM(100+x),FromMM(100+y))
def run(c,a):
    r=subprocess.run(['python3',c+'.py',a],capture_output=True,text=True).stdout
    return {l.strip()[2:] for l in r.splitlines() if l.strip().startswith('- ')}
def trk(b,n,a,c,ly=pcbnew.F_Cu):
    t=pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(FromMM(.2)); t.SetLayer(ly); t.SetNet(b.FindNet(n)); b.Add(t)
def m06(b):
    f=b.FindFootprintByReference('D1')
    for g in list(f.GraphicalItems()):
        if g.GetLayer()==pcbnew.F_SilkS: f.Delete(g)
    f.Reference().SetLayer(pcbnew.F_Fab)
def m07(b): f=b.FindFootprintByReference('C6'); f.SetPosition(P(33.5,9)); f.SetOrientationDegrees(0)
def m09(b): f=b.FindFootprintByReference('C39'); f.SetPosition(P(0,-24))
def m10(b): trk(b,'VBUS',(23.1,-21.2),(23.1,-19.4))
def m11(b): trk(b,'/NRST',(30.5,-8),(31.5,-8),pcbnew.In5_Cu)
def m12(b):
    for t in list(b.GetTracks()):
        q=t.GetPosition(); x,y=q.x/1e6-100,q.y/1e6-100
        if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND' and math.hypot(x,y)>30 and x>0 and y>0: b.Delete(t)
out=[]
for c,m in (('c06_marks',m06),('c07_edge',m07),('c09_decoupling',m09),('c10_hardware',m10),('c11_leftover',m11),('c12_emc',m12)):
    b=pcbnew.LoadBoard(SRC); m(b); pcbnew.SaveBoard('broken.kicad_pcb',b)
    new=run(c,'broken.kicad_pcb')-run(c,SRC); out.append((c,bool(new),sorted(new)[:2]))
d=json.load(open('../kicad/knee_drive_routed.kicad_pro')); d['net_settings']['classes'][0]['clearance']=.1; json.dump(d,open('broken.kicad_pro','w')); n=run('c13_rules','broken.kicad_pro'); out.append(('c13_rules',bool(n),sorted(n)))
# fabrication files: two ground vias 0.05 mm apart in copper, same net, which KiCad's DRC does not report as spacing
b=pcbnew.LoadBoard(SRC)
for x in (0.,.65):
    v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,-27.5)); v.SetDrill(FromMM(.3)); v.SetWidth(FromMM(.6)); v.SetNet(b.FindNet('VBUS')); b.Add(v)
pcbnew.SaveBoard('broken.kicad_pcb',b); subprocess.run(['bash','../fab.sh','broken.kicad_pcb','fab_b'],capture_output=True)
s=open('c05_dfm.py').read().replace('fails[:25]','fails'); open('c05x.py','w').write(s); n=run('c05x','fab_b')-run('c05x','../fab1_ref'); os.remove('c05x.py'); out.append(('c05_dfm',bool(n),sorted(n)[:3]))
for o in out: print('caught' if o[1] else 'MISSED',o[0],o[2])
for f in ('broken.kicad_pcb','broken.kicad_pro','broken.kicad_prl'): os.path.exists(f) and os.remove(f)
shutil.rmtree('fab_b',ignore_errors=True)
