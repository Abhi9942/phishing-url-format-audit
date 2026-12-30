"""Use only locally fitted trusted joblib files from ablate.py and replay.py."""
import os,joblib,pathlib
os.environ.update(FEATURES_DIR='src',PHIUSIIL='../PhiUSIIL_Phishing_URL_Dataset.csv',URLSET='../urlset.csv',TLDEXTRACT_CACHE=os.path.abspath('cache'))
from common import *
import common
common._ex=tldextract.TLDExtract(suffix_list_urls=(),cache_dir=None)
assert tldextract.__version__=='5.4.0'
D=pd.concat([pd.read_csv(k+'.csv').assign(source=k) for k in ['PLOS','Nature','Frontiers']],ignore_index=True)
D=D[D.outcome=='verified'].copy()
assert D.doi.is_unique and D.url.is_unique
D['domain']=D.url.map(reg)
assert set(D.domain).isdisjoint(set(load_phiusiil().g)|set(load_urlset().g))
D['kind']=D.url.map(lambda u:'query' if urlparse(u).query else 'path')
rows=[]
X=mat(D.url)
results=pd.read_csv('replay.csv')
for file in sorted(pathlib.Path('local_models').glob('*.joblib')):
 if file.stem=='primary':seed=-1;cfg='primary'
 else:
  i,cfg=file.stem.split('_',1);seed=int(i)
  if not ((results.seed==seed)&(results.config==cfg)).any():continue
 model,threshold=joblib.load(file)
 scores=model.predict_proba(X)[:,1]
 for row,score in zip(D.itertuples(),scores):
  rows.append([row.source,row.kind,row.doi,seed,cfg,threshold,score,int(score>=threshold)])
 del model
E=pd.DataFrame(rows,columns=['source','kind','doi','seed','config','threshold','score','flag'])
E.to_csv('article_predictions.csv',index=False)
F=E.groupby(['source','kind','seed','config']).flag.agg(['size','sum','mean']).reset_index()
F.to_csv('article_rates.csv',index=False)
print(F.groupby(['source','config'])['mean'].agg(['mean','std','count']))
