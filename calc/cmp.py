from heat import *; from scan import mass
import pickle
i2=1+79/17
V={'A 71 L18':(1+71/17,dict(OURS,L=18.)),'B 75 L17':(1+75/17,dict(OURS,L=17.,Rm=26.,Rsi=26.7,Rri=21.2)),'B 75 L16':(1+75/17,dict(OURS,L=16.,Rm=26.,Rsi=26.7,Rri=21.2)),'C 79 L16':(1+79/17,dict(OURS,L=16.,Rm=27.,Rsi=27.7,Rri=22.2)),
 'B 75 L17 wt3.8 hy2':(1+75/17,dict(OURS,L=17.,Rm=26.,Rsi=26.7,Rri=21.2,wt=3.8,hy=2.0))}
if __name__=='__main__':
    g=[r for r in pickle.load(open('heat.pkl','rb')) if r[0]=='g1'][0]
    with Pool(2) as P: R=P.map(job,[(n,k,4,[0,100,200,350,550,750,950]) for n,(i,k) in V.items()])
    for r in R:
        i1,k=V[r[0]]; N=i1*i2; m=Motor(**k); m.mesh(.003); M=mass(m); J=(M[2]*(k['Rm']-1.4)**2+M[3]*((k['Rri']+k['Rm']-2.8)/2)**2)*1e-9
        s=[]
        for To,wo in((140,.5),(60,2),(45,3),(30,6),(20,12)):
            a=loss(r,N,To,wo); b=loss(g,22.5,To,wo); s.append(round(100*(1-(a[1]+a[2])/(b[1]+b[2])),1))
        print(r[0],'N=%.2f active %.0f g Jref %.4f'%(N,sum(M),J*N*N),'P140=%.0f NI=%.0f'%(loss(r,N,140,.5)[1],loss(r,N,140,.5)[0]),'red%',s)
