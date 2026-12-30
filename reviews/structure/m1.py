# M1: output carrier + 4 pins + support ring + (bonded) ; torque through needles, leg load, reaction options
import sys; from fe import *
h,hf=float(sys.argv[1]),float(sys.argv[2]); m=M('m1'); 
m.step('car','output_carrier','al')
for i in range(4):
    a=np.radians(90*i); m.step(f'pin{i}','pin2','pin',move=(19.5*np.cos(a),19.5*np.sin(a),44.6),rot=None)
m.step('sup','support_ring','al'); m.glue()
P=(19.5,0); D=(12*np.cos(np.pi/4),12*np.sin(np.pi/4))
m.mesh(h,[('cyl',19.5,0,55.6,57.6,3.0,5.2,hf),('cyl',19.5,0,57.6,64.3,3.5,4.6,hf*1.6),('cyl',*D,58.8,67,2.2,3.0,hf*1.6),(24,0,58,2,hf*1.6)])
def needle(sign,i):
    a=np.pi/2*i; c=19.5*np.array([np.cos(a),np.sin(a)]); t=np.array([-np.sin(a),np.cos(a)])*sign
    T=m.tris(lambda x,y,z:(abs(np.hypot(x-c[0],y-c[1])-6)<.02)&(z>45.1)&(z<55.1),f'pin{i}')
    def f(p):
        n=(p[:,:2]-c)/6; q=np.clip(-(n@t),0,None); return np.c_[q*t[0],q*t[1],0*q]   # pushes along t
    F=m.traction(T,f); return F*(1794.9/np.linalg.norm(F.sum(0)))
tq=sum(needle(1,i) for i in range(4)); f0,m0=m.total(tq); print('  torque applied %.2f N·m, net force %s'%(m0[2]/1e3,np.round(f0,2)))
m.add('T140',tq)
# uneven sharing: pin0 at 1.25, others .9167
m.add('T140_K125',needle(1,0)*1.25+sum(needle(1,i) for i in (1,2,3))*(3.75/4*4/3-1/3+0) if False else needle(1,0)*1.25+sum(needle(1,i) for i in (1,2,3))*(2.75/3))
# restraint: shank clamps the front face inside the clamp seat
top=m.nodes(lambda x,y,z:(z>66.999)&(np.hypot(x,y)<20.5),'car'); m.fix(top)
U,S=m.solve('/home/claude/redteam-3253/fe/m1_%g'%hf)
for (c,F),u,s in zip(m.cload.items(),U,S):
    print(' case',c)
    peak(m,s,m.nodes(lambda x,y,z:(abs(np.hypot(x-19.5,y)-4)<.02)&(z>56.7),'car'),'carrier Ø8 hole wall')
    peak(m,s,m.nodes(lambda x,y,z:(z<57.4),'car'),'carrier back face region',2)
    n=m.nodes(lambda x,y,z:(np.hypot(x-19.5,y)<4.85)&(z>55.85)&(z<57.2),'pin0'); peak(m,s,n,'pin neck fillet')
    n=np.unique(m.el['pin0'][1]); peak(m,s,n,'pin0 anywhere',2); n=np.unique(m.el['sup'][1]); peak(m,s,n,'support ring')
    # planet axis tilt over the needle length, from pin centre displacement at z 45.1 and 55.1
    q=[]
    for z0 in (45.1,50.1,55.1):
        nn=m.nodes(lambda x,y,z:(abs(np.hypot(x-19.5,y)-6)<.02)&(abs(z-z0)<.7),'pin0'); q.append(u[nn].mean(0))
    print('    pin0 disp um: y at z45 %.1f, mid %.1f, z55 %.1f -> tangential tilt %.2f mrad, radial tilt %.2f mrad'%(q[0][1]*1e3,q[1][1]*1e3,q[2][1]*1e3,(q[0][1]-q[2][1])/10*1e3,(q[0][0]-q[2][0])/10*1e3))
m.close()
