import pcbnew,math,sys,json,os
from pcbnew import FromMM,ToMM,VECTOR2I
C=100.
def load(p): return pcbnew.LoadBoard(p)
def xy(v): return ToMM(v.x)-C,ToMM(v.y)-C
def polyof(p,ly):
    s=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s,ly,0,5000,pcbnew.ERROR_INSIDE); return s
def pts(s):
    return [[xy(s.Outline(i).CPoint(k)) for k in range(s.Outline(i).PointCount())] for i in range(s.OutlineCount())]
BRD=sys.argv[1] if len(sys.argv)>1 else '../kicad/knee_drive_routed.kicad_pcb'
def end(name,fails,info=''):
    print(f"{name}: {'PASS' if not fails else 'FAIL %d'%len(fails)} {info}")
    for f in fails[:int(__import__('os').environ.get('NF','40'))]: print('   -',f)
    sys.exit(1 if fails else 0)
