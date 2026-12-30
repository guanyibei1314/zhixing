from heat import *; import pickle
NO=(1+79/17)*(1+75/17); PTS=((140,.5),(60,2),(45,3),(30,6),(20,12))
def fix_f(k): return k
V={'基准':G1,'转子半径 -1 mm':dict(G1,Rm=24.,Rsi=24.7,Rri=19.),'转子半径 +1 mm':dict(G1,Rm=26.,Rsi=26.7,Rri=21.),'齿宽 4.9 轭 2.6':dict(G1,wt=4.9,hy=2.6),'齿宽 5.9 轭 3.4':dict(G1,wt=5.9,hy=3.4),'磁钢厚 3.0':dict(G1,hm=3.0,Rri=19.5),'气隙 0.5':dict(G1,Rsi=25.5),'叠厚 22':dict(G1,L=22.),'叠厚 18':dict(G1,L=18.)}
if __name__=='__main__':
    with Pool(2) as P: R=P.map(job,[(n,k,4,[0,100,200,350,550,750,950]) for n,k in V.items()]+[('ours',OURS,4,[0,100,200,350,550,750,950])])
    O=R[-1]; pickle.dump(R,open('sens.pkl','wb')); lo=[];
    def red(o,g,Nb=22.5,fo=1.,fg=1.,kf=1.7):
        s=[]
        for To,w in PTS:
            a=loss(o,NO,To,w,kfe=kf); b=loss(g,Nb,To,w,kfe=kf); s.append(100*(1-(a[1]*fo+a[2])/(b[1]*fg+b[2])))
        return np.array(s)
    print('点',PTS)
    for r in R[:-1]: print(r[0],red(O,r).round(1))
    g=R[0]
    print('G1 槽满率 0.50 / 本机 0.45',red(O,g,fg=.9).round(1)); print('G1 0.40 / 本机 0.45',red(O,g,fg=.45/.40).round(1)); print('本机 0.40 / G1 0.45',red(O,g,fo=.45/.4).round(1))
    print('铁损系数 1.3',red(O,g,kf=1.3).round(1),'2.2',red(O,g,kf=2.2).round(1))
    print('只改速比(G1电机,30.56)',red(g if 0 else g,g).round(1), end=' ');
    s=[]
    for To,w in PTS: a=loss(g,NO,To,w); b=loss(g,22.5,To,w); s.append(100*(1-(a[1]+a[2])/(b[1]+b[2])))
    print(np.round(s,1)); s=[]
    for To,w in PTS: a=loss(O,22.5,To,w); b=loss(g,22.5,To,w); s.append(100*(1-(a[1]+a[2])/(b[1]+b[2])))
    print('只改电机(22.5)',np.round(s,1))
    # random combination
    rng=np.random.default_rng(1); S=[]
    for _ in range(3000):
        o=[red_ for red_ in ()]
        b=R[rng.integers(0,len(V))]; S.append(red(O,b,fg=.45/rng.uniform(.40,.50),fo=.45/rng.uniform(.41,.47),kf=rng.uniform(1.3,2.2)))
    S=np.array(S); print('P5/P50/P95'); print(np.percentile(S,[5,50,95],axis=0).round(0))
