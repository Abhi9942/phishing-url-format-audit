"""Domain-cluster paired intervals conditional on fitted seed-0 models."""
from edits import *
def boot(x,groups,tag,measure):
 values=pd.DataFrame({'v':x,'id':np.asarray(groups)}).groupby('id').v.agg(['sum','size']).to_numpy()
 n=len(values);b=[]
 for _ in range(40):
  ids=rng.integers(n,size=(50,n))
  u=values[ids].sum(axis=1)
  b.extend(u[:,0]/u[:,1])
 lo,hi=np.quantile(b,[.025,.975])
 results.append([tag,measure,len(x),n,np.mean(x),lo,hi])
if __name__=='__main__':
 rng=np.random.default_rng(713);results=[]
 d=load();z=d[np.load('split_0.npy')==2]
 r=pd.read_csv('scores.csv');th=r[(r.seed==0)&(r.test=='validation')].set_index('config').thr
 for src in ['P','U']:
  f=z[z.source==src]
  for c,base in [('MA','M'),('PA','P'),('PH','P')]:
   a=np.load(f'models/{src}_{c}.npy')>=th[c];b=np.load(f'models/{src}_{base}.npy')>=th[base]
   for label,name in [(0,'FPR'),(1,'Recall')]:
    k=(f.y==label).to_numpy()
    boot(a[k]*1.-b[k],f.block[k],src+' '+c+'-'+base,name)
 f=z[(z.source=='P')&(z.y==0)]
 ids=np.random.default_rng(1000).choice(len(f),2000,replace=False)
 for c in cfgs:
  s=np.load(f'models/edits_{c}.npy')
  a=(s>=th[c]).astype(float)
  for k,v in [('root',a[:,1]-a[:,0]),('query_without_path',a[:,2]-a[:,0]),('query_with_root',a[:,3]-a[:,1]),('query_with_path',a[:,8]-a[:,7]),('interaction',a[:,3]-a[:,1]-a[:,2]+a[:,0])]:
   boot(v,f.block.iloc[ids],c,k)
 pd.DataFrame(results,columns='comparison metric n groups change low high'.split()).to_csv('bootstrap.csv',index=False)
 print(pd.read_csv('bootstrap.csv').head(12).to_string())
