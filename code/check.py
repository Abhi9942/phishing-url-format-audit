import os
os.environ.update(FEATURES_DIR='src',PHIUSIIL='../PhiUSIIL_Phishing_URL_Dataset.csv',URLSET='../urlset.csv')
os.environ["TLDEXTRACT_CACHE"] = os.path.abspath("cache")
from common import *
import common,sklearn,sys
print(sys.version,sklearn.__version__,pd.__version__,np.__version__,tldextract.__version__)
P=load_phiusiil();U=load_urlset()
for d in [P,U]:
 a=d.url.str.replace(r'^\w+://','',regex=True)
 print(len(d),pd.crosstab(d.y,a.str.contains('/')*1+a.str.contains(r'\?')*2))
X=mat(P.url);y=P.y.to_numpy();g=pd.read_csv(PHIUSIIL).drop_duplicates('URL').Domain.to_numpy()
rest,te=next(GroupShuffleSplit(1,test_size=.2,random_state=42).split(X,y,g))
i,j=next(GroupShuffleSplit(1,test_size=.2,random_state=17).split(rest,groups=g[rest]))
tr,va=rest[i],rest[j]
m=rf().fit(X[tr],y[tr]);s=m.predict_proba(X[va])[:,1];t=pick(y[va],s)
print('validation',sc(y[va],s,t),'test',sc(y[te],m.predict_proba(X[te])[:,1],t))
L=P.url.iloc[te[y[te]==0]].map(strip_path)
for suf in ['','/','?lang=en','/a;b','/v1.2/en-US/','/a%20b?x=1&y=2']:
 print(suf,(m.predict_proba(mat(L+suf))[:,1]>=t).sum())
common._fv.cache_clear()
