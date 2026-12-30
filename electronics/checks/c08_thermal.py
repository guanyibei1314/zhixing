"""copper contact of the two pads of every small part, from the Gerbers. usage: c08_thermal.py BOARD GERBER_DIR
contact = share of the pad outline (0.03 mm out) that runs over copper. FAIL if one side has more than 0.40 or the two sides differ by more than 0.25"""
import sys; A=sys.argv; import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'c05_dfm.py')).read(); i=src.index('def polys(fn)'); j=src.index('def drills()')
import math,glob,re,gerbonara as gn
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.prepared import prep
exec(src[i:j]); sys.argv=[A[0],A[1]]
from common import *
b=load(A[1]); U={s:polys(glob.glob(A[2]+'/*-%s_Cu.g*'%s)[0]) for s in 'FB'}; rows=[]; fails=[]
for f in b.GetFootprints():
    n=f.GetFPIDAsString(); r=f.GetReference()
    if not re.search(r'_(0402|0603|0805)_',n) and r not in('D3',): continue
    side='B' if f.IsFlipped() else 'F'; ly=pcbnew.B_Cu if side=='B' else pcbnew.F_Cu; c=[]
    for p in f.Pads():
        q=Polygon([(x+100,-y-100) for x,y in pts(polyof(p,ly))[0]]).buffer(.03).exterior; c.append((q.intersection(U[side]).length/q.length,p.GetNetname().split('/')[-1]))
    if len(c)==2: rows.append((round(abs(c[0][0]-c[1][0]),2),r,n.split('_')[-2],[(k,round(v,2)) for v,k in c])); 
rows.sort(reverse=True)
for x in rows:
    if x[0]>.25 or max(v for _,v in x[3])>.40: fails.append('%s %s %s'%(x[1],x[2],x[3]))
if '-v' in A: [print('  ',x) for x in rows[:30]]
end('c08_thermal',fails,'worst difference %.2f (%s)'%(rows[0][0],rows[0][1]))
