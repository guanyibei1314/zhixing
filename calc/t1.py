from fe import *; import time
t=time.time(); m=Motor(); m.mesh(0.01); print(len(m.xy),len(m.T),'mesh',time.time()-t, 'Ahalf',m.Ahalf,[ (k,round(m.area[m.reg==k].sum(),1)) for k in range(5)], m.phase[:12])
print(pi*(37.5**2-28.2**2))
t=time.time(); print(m.solve(),m.it,time.time()-t,m.lam)
for q in(100,-100,300,600,1000): t=time.time(); print(q,m.dq(q),m.it,time.time()-t)
print('check 1.5*p*lam*NI',1.5*m.p*m._te[2]*100)
