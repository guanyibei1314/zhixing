"""Output carrier + planet pin + rear support ring (+optional RA5008 inner ring), 90 deg cyclic sector, contact, torque only.
usage: sector.py job h Tshock[N.m] mu clearance_mm(dia,-=interference) plastic(0/1) ring(0/1) [Kg]"""
import cadquery as cq,numpy as np,sys
from fe import *
job=sys.argv[1]; h=float(sys.argv[2]); T=float(sys.argv[3]); mu=float(sys.argv[4]); clr=float(sys.argv[5]); pl=int(sys.argv[6]); br=int(sys.argv[7]); Kg=float(sys.argv[8]) if len(sys.argv)>8 else 1.15
CT=__import__('os').environ.get('CT','NODE TO SURFACE')
D=sys.argv[9] if len(sys.argv)>9 else 'step'
W=cq.Workplane; box=W('XY').polyline([(0,0),(60,-60),(60,60)]).close().extrude(90).translate((0,0,30))
g=lambda n:cq.importers.importStep(D+'/%s.step'%n)
car=g('output_carrier')
# wire-insert threads remove Ø4.9 (M4), not the drawn drill
for a in(29,-29): car=car.cut(W('XY',origin=(17*np.cos(np.radians(a)),17*np.sin(np.radians(a)),59)).circle(2.45).extrude(9))
car=car.intersect(box).val(); ring=g('support_ring').intersect(box).val()
Rn=4.
pin=g('pin20').translate((19.5,0,44.6))
pin=pin.val(); dw=W('XY',origin=(0,0,59)).pushPoints([(12*np.cos(a),12*np.sin(a)) for a in(np.pi/4,-np.pi/4)]).circle(2.5).extrude(8).intersect(box).solids().vals()
gr=[('car',[car]),('pin',[pin,ring]),('dow',[cq.Compound.makeCompound(dw)])]
if br: gr.append(('brg',[W('XY',origin=(0,0,57.4)).circle(28.8).circle(25).extrude(8).intersect(box).val()]))
def sz(x,y,z):
    r=np.hypot(x-19.5,y); d=np.sqrt(max(0,abs(r-4)-.3)**2+max(0,57.6-z if z>57.6 else 55.9-z if z<55.9 else 0)**2+(0 if z<57.6 else (z-57.6)**2)*1.)
    d2=np.sqrt(max(0,abs(r-4)-.2)**2+max(0,z-64.2)**2+max(0,56.6-z)**2)
    return min(h+.4*d, 2.2*h+.4*d2)
isL=lambda c,t:(-1 if abs(c[1]+c[0])<1e-3 else 1 if abs(c[1]-c[0])<1e-3 else 0)
m=Mesh(gr,sz,h,1.6,cyc=(np.pi/2,isL)); print(job,'nodes',len(m.nid),'cyc',m.ncyc,'mesh %.0fs, %d elements straightened'%(m.time,m.nfix),flush=True); assert len(m.nid)<95000,len(m.nid)
qp=np.unique(m.el['pin0']); X=m.x[m.ix[qp]]; dx,dy=X[:,0]-19.5,X[:,1]; r=np.hypot(dx,dy); k=(X[:,2]>56.25)&(r<4.3); w=np.clip((X[:,2]-56.25)/.4,0,1)*np.clip((r-2)/2,0,1)*k
SH=np.zeros_like(X); SH[:,0]=dx/np.maximum(r,1e-9)*w*(-clr/2); SH[:,1]=dy/np.maximum(r,1e-9)*w*(-clr/2)
import io; f=io.StringIO()
ax=(19.5,0)
S=lambda t,v:m.faces(m.surf(t,v),v)
hole=m.surf(cylf(m,ax,4.,56,64.2),'car'); neck=m.surf(cylf(m,ax,Rn,56.6,63.95),'pin0'); assert hole and neck,(hole,neck)
pad=m.surf(planef(m,55.85,lambda c:np.hypot(c[0]-19.5,c[1])<10),'car'); sh=m.surf(planef(m,55.85,lambda c:np.hypot(c[0]-19.5,c[1])<6),'pin0'); assert pad and sh
dh=[t for s in(1,-1) for t in m.surf(cylf(m,(12/2**.5,s*12/2**.5),2.5,58.9,67.1),'car')]; dc=[t for s in(1,-1) for t in m.surf(cylf(m,(12/2**.5,s*12/2**.5),2.5,58.9,67.1),'dow')]; assert dh and dc
surface(f,'HOLE',m.faces(hole,'car')); surface(f,'NECK',m.faces(neck,'pin0')); surface(f,'PAD',m.faces(pad,'car')); surface(f,'SHO',m.faces(sh,'pin0')); surface(f,'DH',m.faces(dh,'car')); surface(f,'DC',m.faces(dc,'dow'))
pairs=[('HOLE','NECK'),('PAD','SHO'),('DH','DC')]
if br:
    j=m.surf(cylf(m,(0,0),25.,57.3,65.5),'car'); b=m.surf(cylf(m,(0,0),25.,57.3,65.5),'brg'); surface(f,'JR',m.faces(j,'car')); surface(f,'BR',m.faces(b,'brg')); pairs.append(('JR','BR'))
# matched cyclic nodes: rotate the low face onto the high face, write MPCs in local cylindrical terms
lo=np.unique(np.concatenate([m.nid[abs(m.x[:,1]+m.x[:,0])<1e-6]])); hi=m.nid[abs(m.x[:,1]-m.x[:,0])<1e-6]
from scipy.spatial import cKDTree
vof={}; 
for n,q in m.el.items():
    for k in np.unique(q): vof.setdefault(k,n[:3])
prs=[]
for part in set(vof.values()):
    L=[n for n in lo if vof[n]==part]; H=[n for n in hi if vof[n]==part]; assert len(L)==len(H),(part,len(L),len(H))
    if not L: continue
    d,i=cKDTree(m.P(np.array(H))).query(rot(m.P(np.array(L)),np.pi/2)); assert d.max()<1e-4; prs+=[(L[k],H[i[k]]) for k in range(len(L)) if L[k]!=H[i[k]]]
fixd=set(int(n) for n in m.nid if vof[n]=='dow' and m.P(n)[2]>66.999)
dep=[]
f.write('*EQUATION\n')
for a,b in prs:            # u_hi = R(90) u_lo : ux_hi=-uy_lo, uy_hi=ux_lo
    if b in fixd: continue
    f.write('2\n%d,1,1.,%d,2,1.\n2\n%d,2,1.,%d,1,-1.\n2\n%d,3,1.,%d,3,-1.\n'%(b,a,b,a,b,a))
m.x[m.ix[qp]]+=SH; body_=f.getvalue(); f=open('run/%s.inp'%job,'w'); base(f,m); f.write(body_); f.write('*NSET, NSET=FIX\n'); wr(f,sorted(fixd))
# weak axial hold for the ring/pin group is by shoulder + friction; carrier held axially at the clamped flange face rim (bolt clamp), one ring of nodes
ax_=[int(n) for n in m.nid if vof[n]=='car' and abs(m.P(n)[2]-67)<1e-6 and np.hypot(*m.P(n)[:2])>7.2]
hs=set(int(n) for n in hi); ax_=[n for n in ax_ if n not in hs]
f.write('*NSET, NSET=FACE\n'); wr(f,ax_)
pz=[int(n) for n in m.nid if vof[n]=='pin' and abs(m.P(n)[2]-63.9)<1e-6]; f.write('*NSET, NSET=PEND\n'); wr(f,pz)
E_AL='71700,0.33'
f.write('*MATERIAL, NAME=ST\n*ELASTIC\n210000,0.3\n*MATERIAL, NAME=AL\n*ELASTIC\n%s\n'%E_AL)
if pl: f.write('*PLASTIC\n503.,0.\n525.,0.01\n545.,0.03\n572.,0.10\n')   # 7075-T6: yield 503, near-flat hardening to Rm 572
for n in m.el: f.write('*SOLID SECTION, ELSET=E%s, MATERIAL=%s\n'%(n,'AL' if n in('car','pin1') else 'ST'))
f.write('*SURFACE INTERACTION, NAME=SI\n*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR\n%g,,\n'%6e5)
if mu>0: f.write('*FRICTION\n%g,%g\n'%(mu,6e4))
for a,b in pairs: f.write('*CONTACT PAIR, INTERACTION=SI, TYPE=%s\n%s, %s\n'%(CT,a,b))
f.write('*BOUNDARY\nFIX,1,3\nFACE,3,3\n')
f.write('*BOUNDARY\n%d,3,3\n'%pz[0])
P=T*1e3/(4*19.5)*Kg; body=m.surf(cylf(m,ax,6.,41.8,55.9),'pin0')
F=m.load(body,lambda x,n:np.where((np.abs(x[:,2:3]-50.1)<5)&(n[:,1:2]<0),1.,0.)*np.abs(n[:,1:2])*np.array([[0,1.,0]]),total=(0,P,0)); F[:,[0,2]]=0
zc=(F[:,1]*m.x[:,2]).sum()/P; 
if clr<-.005:
    f.write('*STEP, NLGEOM=NO, INC=60\n*STATIC\n1.,1.,1e-3,1.\n*CLOAD\n'); cload(f,m,F*1e-3); f.write('*NODE FILE, FREQUENCY=99\nU\n*EL FILE, FREQUENCY=99\nS%s\n*END STEP\n'%(',PEEQ' if pl else ''))
f.write('*STEP, NLGEOM=NO, INC=100\n*STATIC\n%s\n*CLOAD\n'%('0.1,1.,1e-5,0.25' if pl else '1.,1.,1e-3,1.')); cload(f,m,F)
f.write('*NODE PRINT, NSET=FIX, TOTALS=ONLY, FREQUENCY=99\nRF\n*NODE FILE, FREQUENCY=99\nU\n*EL FILE, FREQUENCY=99\nS%s\n*CONTACT FILE, FREQUENCY=99\nCDIS,CSTR\n*END STEP\n'%(',PEEQ' if pl else '')); f.close()
np.savez('run/%s.npz'%job,nid=m.nid,x=m.x,car=np.unique(m.el['car']),pin=np.unique(m.el['pin0']),ring=np.unique(m.el['pin1']))
print('load %.0f N at z=%.2f'%(P,zc),flush=True); ok=ccx(job)
from post import post; post(job,T,Kg)
