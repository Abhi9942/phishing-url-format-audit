"""Offline external scoring. Never open benchmark or feed URLs."""
from edits import *
def kind(u):
 p=urlparse(normalize_url(u))
 return 'query' if p.query else 'bare' if p.path=='' else 'root' if p.path=='/' else 'path'
def external():
 d=load();excluded=set(d.g)|set(d.site)
 data=[]
 def add(src,urls):
  for u in urls:
   r=canonical(u)
   if r and r not in excluded and reg(u) not in excluded:
    data.append([src,u,r,kind(u)])
 for src in ['PLOS','Nature','Frontiers','verification']:
  path='../code/'+src+'.csv' if src!='verification' else 'verification.csv'
  a=pd.read_csv(path);add(src,a[a.outcome=='verified'].url)
 for src in ['books','apis','python','self']:
  text=Path('../code/'+src+'.md').read_text(encoding='utf8')
  links=[x.split('#')[0] for x in re.findall(r'\]\((https://[^\s)]+)\)',text)]
  add(src,[u for u in links if '@' not in u and '.' in host(u) and reg(u) not in ['bit.ly','tinyurl.com','t.co','goo.gl']])
 t=pd.read_csv('../tranco.csv',header=None)[1].astype(str).tolist()
 rng=random.Random(7)
 for i,(lo,hi) in enumerate([(0,1000),(1000,10000),(10000,100000),(100000,len(t))]):
  add('rank'+str(i+1),rng.sample(t[lo:hi],min(5000,hi-lo)))
 pt=pd.read_csv('../phishtank.csv');add('PhishTank',pt.url.drop_duplicates())
 op=Path('../open.txt').read_bytes()
 assert hashlib.sha1(b'blob '+str(len(op)).encode()+b'\0'+op).hexdigest()=='cdc022502da20cf2470aeed253d406cbfb6fda50'
 add('OpenPhish',op.decode().splitlines())
 e=pd.DataFrame(data,columns=['source','url','domain','kind']).drop_duplicates(['url']).reset_index(drop=True)
 assert set(e.domain).isdisjoint(excluded)
 print(e.groupby('source').domain.agg(['size','nunique']),flush=True)
 return e
if __name__=='__main__':
 e=external();X=matrices(e.url);B=matrices(e.url.map(strip_path))
 ix=e.source.isin(['verification','Nature','Frontiers','PLOS'])
 e['set']=np.select([ix,e.source.str.startswith('rank'),e.source.isin(['books','apis','python','self'])],['article','Tranco','directory'],default=e.source)
 print(e[ix].groupby(['source','kind']).domain.agg(['size','nunique']),flush=True)
 print('article domains',e[ix].domain.nunique(),flush=True)
 A=e.loc[ix,['source','url','kind','domain']].copy()
 groups=[]
 for cols in [['source','kind'],['source'],['set','kind'],['set']]:
  for k,ids in e.groupby(cols).indices.items():
   k=k if isinstance(k,tuple) else (k,)
   groups.append((cols[0],k[0],k[1] if len(k)>1 else 'all',ids))
 rows=[]
 for seed in range(10):
  for c in cfgs:
   while True:
    try:
     r=pd.read_csv('scores.csv')
     if ((r.seed==seed)&(r.config==c)).any():break
    except pd.errors.EmptyDataError:pass
    time.sleep(5)
   m,t=model(seed,c)
   s=score(m,c,X,B);flags=(s>=t).astype(int)
   del m
   A[f'{seed}_{c}']=flags[ix]
   for level,src,k,i in groups:
    rows.append([seed,c,level,src,k,len(i),e.domain.iloc[i].nunique(),flags[i].sum(),flags[i].mean(),pd.Series(flags[i]).groupby(e.domain.to_numpy()[i]).mean().mean()])
  A.to_csv('article_flags.csv',index=False)
  pd.DataFrame(rows,columns='seed config level source kind n domains alerts rate equal_domain'.split()).to_csv('external.csv',index=False)
  print('seed',seed,flush=True)
