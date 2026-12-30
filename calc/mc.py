from heat import *; import pickle
NO=(1+79/17)*(1+75/17); PTS=((140,.5),(60,2),(45,3),(30,6),(20,12),(10,18)); R=pickle.load(open('sens.pkl','rb'))
def pre(r,N): return np.array([[loss(r,N,T,w,kfe=1.)[1],loss(r,N,T,w,kfe=1.)[2]] for T,w in PTS])
O=pre(R[-1],NO); B=[pre(r,22.5) for r in R[:-1]]; print('ours W',O.round(1).tolist()); print('G1 W',B[0].round(1).tolist())
rng=np.random.default_rng(1); S=[]
for _ in range(20000):
    b=B[rng.integers(len(B))]; k=rng.uniform(1.3,2.2); S.append(100*(1-(O[:,0]*.45/rng.uniform(.40,.47)+k*O[:,1])/(b[:,0]*.45/rng.uniform(.40,.50)+k*b[:,1])))
S=np.array(S); print(PTS); print('P5',np.percentile(S,5,axis=0).round()); print('P50',np.percentile(S,50,axis=0).round()); print('P95',np.percentile(S,95,axis=0).round()); print('share >=40%',(S>=40).mean(0).round(2))
# walking-type mixed cycle, estimated weights
wt=np.array([0,.2,.3,.3,.15,.05]); k=1.7
print('mixed',100*(1-((O[:,0]+k*O[:,1])*wt).sum()/((B[0][:,0]+k*B[0][:,1])*wt).sum()))
