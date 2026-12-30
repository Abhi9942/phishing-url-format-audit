"""Within-host tests on authentic P test origins. No network."""
from experiment import *
import time
cfgs=['P','U','M','PH','PD','PA','MA']
def score(m,c,X,origin):
 x=origin if c=='PH' else np.delete(X,[2,3,7,27],axis=1) if c=='PD' else X
 return m.predict_proba(x)[:,1]
def model(seed,c):
 return joblib.load(f'models/{seed}_{c}.joblib')
if __name__=='__main__':
 d=load()
 y=d.y.to_numpy();p=d.source.to_numpy()=='P'
 mask=p&(y==0)
 origins=d.url[mask].map(strip_path)
 assert (origins==d.url[mask]).all()
 b=matrices(origins);s=matrices(origins+'/')
 suffixes=['','/','?lang=en','/?lang=en','/v1.2/en-US/','/a;b','/a%20b?x=1&y=2','/catalog','/catalog?lang=en']
 out=[];counts=[]
 for (source,label),df in d.groupby(['source','y']):
  u=df.url.str.replace(r'^\w+://','',regex=True)
  k=u.str.contains('/')*1+u.str.contains(r'\?')*2
  counts.append([source,label,len(k),*[int((k==i).sum()) for i in range(4)]])
 pd.DataFrame(counts,columns='source y n neither slash query both'.split()).to_csv('markers.csv',index=False)
 for seed in range(10):
  while not Path(f'split_{seed}.npy').exists():time.sleep(6)
  te=np.load(f'split_{seed}.npy')[mask]==2
  ids=np.flatnonzero(te)
  n=len(ids);subset=np.random.default_rng(1000+seed).choice(ids,2000,replace=False)
  xs=[b[ids],s[ids]]+[matrices(origins.iloc[subset]+su) for su in suffixes[2:]]
  stack=np.vstack(xs);base=np.vstack([b[ids],b[ids]]+[b[subset]]*(len(xs)-2))
  loc=np.searchsorted(ids,subset)
  for c in cfgs:
   while True:
    try:
     r=pd.read_csv('scores.csv')
     if ((r.seed==seed)&(r.config==c)).any():break
    except pd.errors.EmptyDataError:pass
    time.sleep(5)
   m,t=model(seed,c)
   scores=np.split(score(m,c,stack,base),np.cumsum([len(x) for x in xs])[:-1])
   del m
   for j,su in enumerate(suffixes):
    a=scores[0] if j<2 else scores[0][loc];v=scores[j];aa=a>=t;vv=v>=t
    out.append([seed,c,su or 'none',len(a),int(aa.sum()),int(vv.sum()),int((~aa&vv).sum()),int((aa&~vv).sum()),vv.mean(),(v-a).mean()])
   if seed==0:
    np.save(f'models/edits_{c}.npy',np.column_stack([scores[0][loc],scores[1][loc]]+scores[2:]))
   if c=='PH':assert all(np.allclose(v,scores[0] if j<2 else scores[0][loc]) for j,v in enumerate(scores))
  pd.DataFrame(out,columns='seed config suffix n base alarms up down rate score_delta'.split()).to_csv('edits.csv',index=False)
  print(seed,'done',flush=True)
