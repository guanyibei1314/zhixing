"""Stage-2 face load factor from pin tilt: planet rigid on the pin, tooth line q=c*(d+th*z)+ on both meshes, th from the contact FE (linear in load and load position).
Face 10.5 mm (VER), c = c_gamma per mesh 14..20 N/(mm um) (ISO 6336-1 order of size, 20 for a solid spur pair), lead crown optional."""
import numpy as np
z=np.linspace(-5.25,5.25,801); dz=z[1]-z[0]
def go(T,A0,A1,c=17.,crown=0.,corr=0.,Kg=1.15):
    F=T*1e3/78*Kg; fr=F/4128.; e=0.
    for _ in range(400):
        th=fr*(A0+A1*e)*1e0+corr   # um per mm = mrad
        g=lambda d:np.clip(d+th*z-crown*(z/5.25)**2,0,None)*c
        lo,hi=-300,300
        for _ in range(60):
            d=(lo+hi)/2; s=g(d).sum()*dz
            if s<F/2: lo=d
            else: hi=d
        q=g(d); en=(q*z).sum()/q.sum(); e+=.3*(en-e)
    return th*10.5,q.max()*10.5/(F/2),e,(q>0).mean()
# slope sign: tilt relieves the rear, so load goes toward the carrier (+z). th here = +|slope|, decreasing as e grows
for nm,A0,A1 in(('one-sided carrier (as drawn)',7.3,-.94),('two-sided, posts+dowel',2.47,-.42)):
    print(nm)
    for T in(50,140,280):
        for c,cr,co in((14,0,0),(20,0,0),(17,6,0)): r=go(T,A0,A1,c,cr,co); print('  T=%3d c=%d crown=%d: tilt over face %.1f um, KHb %.2f, load centre +%.1f mm toward carrier, face in contact %.0f%%'%(T,c,cr,*r[:3],100*r[3]))
print('=== ROUND 4 built geometry: slope 2.6 mrad at 4128 N even load, -0.42 mrad per mm load shift')
import itertools
for T in(40,50,140,280):
    a=[go(T,2.6,-.42,c,cr,0) for c in(14,17,20) for cr in(0,4)]; b=[go(T,2.6,-.42,17,4,co) for co in(-5/10.5,5/10.5)]
    print('T=%3d: tilt %.1f-%.1f um, KHb %.2f-%.2f (17 N/mm/um, crown 4: %.2f), centre +%.1f mm; with +-5 um helix error %.2f-%.2f'%(T,min(r[0] for r in a),max(r[0] for r in a),min(r[1] for r in a),max(r[1] for r in a),go(T,2.6,-.42,17,4)[1],go(T,2.6,-.42,17,4)[2],*[r[1] for r in b]))
