from ring import *; import sys
Ft=140e3/4/5.6470588/6.8; aw=acos((79-31)*.4*cos(AL)/19.5)
A2=dict(m=.8,z=79,x=.392,rt=31.115,rf=32.915,OD=69.2,b=10.5,aw=aw,rload=31.75,h=.07)
i1,i2=75/17+1,79/17+1; F1=140e3/i1/i2/.97/4/4.25; aw1=acos((75-29)*.25*cos(AL)/11.7)
A1=dict(m=.5,z=75,x=.45,rt=18.475,rf=19.6,OD=41.6,b=7.,aw=aw1,rload=18.87,h=.05,rho=.16)
c=sys.argv[1]; ringfe.INDEX=c in 'fghm'
if c=='a': case('ring2 supported, 8 grooves Ø70.2',Ft=Ft,ng=8,gc=70.2,gap=0.,pgap=0.,k0=(0,4,9),**A2)
if c=='b': case('ring2 30um radial play, 8 grooves Ø70.2',Ft=Ft,ng=8,gc=70.2,gap=.03,pgap=.0,k0=(0,4,9),**A2)
if c=='c': case('ring2 30um play, 4 grooves Ø70.2',Ft=Ft,ng=4,gc=70.2,gap=.03,pgap=.0,k0=(0,9),**A2)
if c=='d': case('ring2 280, 30um play, 8 grooves',Ft=2*Ft,ng=8,gc=70.2,gap=.03,pgap=.0,k0=(0,4),**A2)
if c=='e': case('ring1 free barrel (held far away)',Ft=F1,gap=.5,**A1)

if c=='f': case('ring2 grooves indexed behind teeth, supported',Ft=Ft,ng=8,gc=70.2,gap=0.,pgap=0.,k0=(-1,0,1),**A2)
if c=='g': case('ring2 grooves indexed, 25um play at bore and pins',Ft=Ft,ng=8,gc=70.2,gap=.025,pgap=.025,k0=(-1,0,1),**A2)
if c=='h': case('ring2 grooves indexed, 280',Ft=2*Ft,ng=8,gc=70.2,gap=.025,pgap=.025,k0=(0,1),**A2)
if c=='i': case('ring2 no grooves, bonded (supported both ways)',Ft=Ft,ng=0,gap=0.,k0=(0,),**A2)
if c=='j': case('ring2 no grooves, 25um play',Ft=Ft,ng=0,gap=.025,k0=(0,),**A2)
if c=='k': case('ring2 grooves as drawn, 25um play at both',Ft=Ft,ng=8,gc=70.2,gap=.025,pgap=.025,k0=(0,4,9),**A2)
if c=='l': case('ring2 grooves as drawn 280, 25um both',Ft=2*Ft,ng=8,gc=70.2,gap=.025,pgap=.025,k0=(0,9),**A2)

if c=='m': case('ring2 bonded, 8 idle grooves behind teeth',Ft=Ft,ng=8,gc=70.2,gap=0.,k0=(-1,0,1),bond=True,**A2)
if c=='n': case('ring2 bonded, 8 idle grooves as drawn',Ft=Ft,ng=8,gc=70.2,gap=0.,k0=(0,9),bond=True,**A2)
