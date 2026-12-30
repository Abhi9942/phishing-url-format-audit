"""Global grouped URL experiments. Run from this folder with the pinned dependencies."""
import os
os.environ.update(FEATURES_DIR='src',PHIUSIIL='../PhiUSIIL_Phishing_URL_Dataset.csv',URLSET='../urlset.csv',TLDEXTRACT_CACHE=os.path.abspath('cache'))
import common,joblib,hashlib
from common import *
from features import FEATURE_NAMES,normalize_url
from pathlib import Path
assert tldextract.__version__=='5.4.0'
common._ex=tldextract.TLDExtract(suffix_list_urls=(),cache_dir=None)
def canonical(u):
 try:
  h=(urlparse(normalize_url(u)).hostname or '').rstrip('.').lower()
  if not h.isascii():h=h.encode('idna').decode()
  return reg(h) if h else ''
 except (ValueError,UnicodeError):return ''
def load():
 d=pd.concat([load_phiusiil().assign(source='P'),load_urlset().assign(source='U')],ignore_index=True)
 d['site']=d.url.map(canonical)
 d=d[(d.site!='')&(d.g!='')].reset_index(drop=True)
 # Coalesce aliases under either grouping rule, including dot/IDN variants.
 parent={}
 def root(x):
  while x in parent:x=parent[x]
  return x
 for a,b in zip(d.g,d.site):
  x,y=root(a),root(b)
  if x!=y:parent[max(x,y)]=min(x,y)
 d['block']=d.site.map(root)
 return d
def matrices(urls):
 return np.asarray([common.features_vector(x) for x in urls],dtype=np.float32)
def run():
 d=load();g=d.block.to_numpy();y=d.y.to_numpy();p=(d.source=='P').to_numpy()
 print(d.groupby(['source','y']).size(),d.block.nunique(),flush=True)
 X=matrices(d.url);orig=d.url.map(strip_path)
 H=X.copy();idx=np.flatnonzero(d.url!=orig);H[idx]=matrices(orig.iloc[idx])
 eligible=((y==0)|d.url.map(has_path).to_numpy())
 rows=[];checks=[];Path('models').mkdir(exist_ok=True)
 for seed in range(10):
  tr,va,te=split3(g,seed);part=np.zeros(len(d),dtype='uint8');part[va]=1;part[te]=2
  np.save(f'split_{seed}.npy',part)
  for col in ['g','site','block','url']:
   a,b,c=[set(d[col].iloc[i]) for i in [tr,va,te]]
   overlap=[len(a&b),len(a&c),len(b&c)]
   assert not any(overlap)
   checks.append([seed,col,len(a),len(b),len(c),*overlap])
  pd.DataFrame(checks,columns='seed rule train val test train_val train_test val_test'.split()).to_csv('overlap.csv',index=False)
  aug=H.copy();ii=tr[y[tr]==0];rng=random.Random(seed)
  aug[ii]=matrices([v+synthetic_path(rng) for v in orig.iloc[ii]])
  for cfg in ['P','U','M','PH','PD','PA','MA']:
   train_mask=(~p if cfg=='U' else p if cfg.startswith('P') else np.ones(len(p),bool))
   a=tr[train_mask[tr]];b=va[train_mask[va]]
   xx=H if cfg=='PH' else X
   if cfg=='PD':xx=np.delete(X,[2,3,7,27],axis=1)
   x1,y1=xx[a],y[a]
   if cfg.endswith('A'):
    i=a[eligible[a]];x1=np.vstack((x1,aug[i]));y1=np.concatenate((y1,y[i]))
   m=rf().fit(x1,y1);v=m.predict_proba(xx[b])[:,1];t=pick(y[b],v)
   assert sc(y[b],v,t)['fpr']<=.01
   joblib.dump((m,t),f'models/{seed}_{cfg}.joblib')
   for name,i in [('validation',b),('P',te[p[te]]),('U',te[~p[te]])]:
    s=v if name=='validation' else m.predict_proba(xx[i])[:,1]
    rows.append(dict(seed=seed,config=cfg,test=name,**sc(y[i],s,t)))
    if seed==0 and name!='validation':np.save(f'models/{name}_{cfg}.npy',s)
   if seed==0 and cfg=='P':
    for name,i in [('P',te[p[te]]),('U',te[~p[te]])]:
     rows.append(dict(seed=seed,config='P_stripped',test=name,**sc(y[i],m.predict_proba(H[i])[:,1],t)))
   pd.DataFrame(rows).to_csv('scores.csv',index=False)
   print(seed,cfg,round(t,6),flush=True)
   del m,x1
if __name__=='__main__':run()
