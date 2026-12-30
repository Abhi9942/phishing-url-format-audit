"""Standalone P ablation and primary replication. Run with tldextract 5.4.0."""
import os,joblib
os.environ.update(FEATURES_DIR='src',PHIUSIIL='../PhiUSIIL_Phishing_URL_Dataset.csv',TLDEXTRACT_CACHE=os.path.abspath('cache'))
from common import *
from features import FEATURE_NAMES
assert tldextract.__version__=='5.4.0'
P=load_phiusiil();X=mat(P.url);y=P.y.to_numpy();g=pd.read_csv(PHIUSIIL).drop_duplicates('URL').Domain.to_numpy()
rest,te=next(GroupShuffleSplit(1,test_size=.2,random_state=42).split(X,y,g))
i,j=next(GroupShuffleSplit(1,test_size=.2,random_state=17).split(rest,groups=g[rest]))
rows=[]
def fit(tr,va,te,seed,name,drop):
 x=X[:,[k for k,n in enumerate(FEATURE_NAMES) if n not in drop]]
 m=rf().set_params(n_jobs=3).fit(x[tr],y[tr])
 v=m.predict_proba(x[va])[:,1];t=pick(y[va],v)
 r=sc(y[te],m.predict_proba(x[te])[:,1],t)
 rows.append(dict(seed=seed,model=name,validation_fpr=sc(y[va],v,t)['fpr'],**r))
 pd.DataFrame(rows).to_csv('ablation.csv',index=False)
 print(seed,name,r['rec'],r['fpr'],flush=True)
 if name=='primary':
  assert (r['tp'],r['fp'],r['tn'],r['fn'])==(13695,297,26626,6014)
  os.makedirs('local_models',exist_ok=True);joblib.dump((m,t),'local_models/primary.joblib')
fit(rest[i],rest[j],te,-1,'primary',[])
fit(rest[i],rest[j],te,-1,'drop_length',['path_length'])
for seed in range(10):
 tr,va,te=split3(P.g.to_numpy(),seed)
 mask=np.zeros(len(P),dtype=np.int8);mask[va]=1;mask[te]=2
 np.save(f'Ponly_{seed}.npy',mask)
 fit(tr,va,te,seed,'full',[])
 fit(tr,va,te,seed,'drop_four',['path_length','query_length','path_depth','has_double_slash_path'])
