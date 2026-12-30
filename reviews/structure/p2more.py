import math as m; pi=m.pi
print('lock nut: contact annulus r25.6-26.7 %.0f mm2; seat pressure at 17.3 kN %.0f MPa'%(pi*(26.7**2-25.6**2),17.3e3/(pi*(26.7**2-25.6**2))))
# cold after hot tightening
print('nut spanner slots: 110 N·m / r27.4 / 6 = %.0f N per slot, on 1.4 x 2.0 deep = %.0f MPa; if 3 of 6 bear %.0f'%(110e3/27.4/6,110e3/27.4/6/2.8,2*110e3/27.4/6/2.8))
print('nut slot floor r27.5-? ligament to thread: slots r26.5..30.5 -> remaining r%.2f-%.2f'%(24.625,26.5))
F=1480; print('post dowel Ø4: F %d N, shear %.0f MPa, bearing in 2.2 mm ring %.0f, post 5.9 mm incl. moment F*(1+6e/L)/dL: %.0f'%(F,F/12.57,F/8.8,F/(4*5.9)*(1+6*(1.1+2.95)/5.9)))
print('M2.5 csk 0.6 N·m ~1.36 kN x4 (x0.62 min 1/1.6): friction hold per post at mu .12: %.0f N against 1215-1480'%(1360/1.6*.12))
print('blind reamed dowel hole: 6.2 deep, dowel takes 5.9; H6 reamer lead ~1-1.5 mm -> full-size depth ~4.7-5.2 => dowel stands proud %.1f-%.1f mm'%(5.9-5.2,5.9-4.7))
print('press-ring: 4 pins (3-29um) + 4 dowels into ring')
# shank screws/dowels combined with two-face etc
for P in (7,): pass
# FKM static ultimate: jm 2.0 vs jp 1.5 (memory)
print('7075: Rp/1.5=%.0f, Rm/2=%.0f'%(503/1.5,572/2))
# SH with combined KHb
for T,S,k0,ks in((280,1.16,1.12,(1.51,1.95)),(140,1.53,1.23,(1.49,1.95)),(50,1.23,1.56,(1.87,1.95))): print('  %d N·m SH ENG %.2f -> %.2f..%.2f with FEA two-sided KHb %s instead of %.2f'%(T,S,S*m.sqrt(k0/ks[1]),S*m.sqrt(k0/ks[0]),ks,k0))
# stop: load on parts if 500-600
for T in (440,620): print('  end stop %d N·m: ring-2 land bond SF %.2f; output bearing n/a; shank dowel %.0f N'%(T,229/(T*79/96),T/4/.013))
# hot insertion of ring in housing fit for cure at 65C
print('cure at 65 C: gap grows %.0f um radial over cold 5-30'%(12.1e-6*34.6*45*1e3))
