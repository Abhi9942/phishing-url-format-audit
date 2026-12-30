from edits import *
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.pipeline import make_pipeline
import sys
w=Path(sys.argv[1])
if (w/'d').exists():d=pd.read_pickle(w/'d')
else:d=load()
X=np.load(w/'x.npy') if (w/'x.npy').exists() else matrices(d.url)
def norm(u):return re.sub(r'^((?:[A-Za-z]+://)?[^/?#]+)/(?=[?#]|$)',r'\1',u)
p=d.source.eq('P').values;y=d.y.values
vec=HashingVectorizer(analyzer='char',ngram_range=(3,5),n_features=262144,dtype=np.float32)
C=vec.transform(d.url)
rows=[]
for seed in range(10):
 part=np.load(f'split_{seed}.npy');p=d.source.eq('P').values;y=d.y.values
 f=d[p&(part==2)&(y==0)]
 a=f.drop_duplicates('block').sample(2000,random_state=713).url
 L=[u+s for s in ['','/','?lang=en','/?lang=en','/catalog'] for u in a]
 Z=matrices(L);N=X.copy();r=d.url.map(norm);i=r!=d.url;N[i]=matrices(r[i]);R=matrices(list(map(norm,L)))
 for src in ['M','P']:
  tr,va,te=[np.flatnonzero((part==j)&(p if src=='P' else True)) for j in range(3)]
  for name,m,x,z in [('raw',None,X,Z),('norm',rf(),N,R),('logit',make_pipeline(StandardScaler(),LogisticRegression(max_iter=500)),X,Z),('boost',HistGradientBoostingClassifier(early_stopping=False,random_state=42),X,Z),('char',LogisticRegression(solver='liblinear',random_state=42),C,vec.transform(L))]:
   if m is None:m,t=model(seed,src)
   else:
    m.fit(x[tr],y[tr])
    if name=="norm":m.n_jobs=1
    t=pick(y[va],m.predict_proba(x[va])[:,1])
   flags=m.predict_proba(z)[:,1]>=t
   j=te[p[te]&(y[te]==1)]
   b,r,q,h,k=flags.reshape(5,-1).sum(1)/20
   recall=round(100*(m.predict_proba(x[j])[:,1]>=t).mean(),2)
   rows.append([seed,src,name,round(t,6),b,r,q,h,k,round(h-q-r+b,3),recall])
   print(seed,src,name,flush=True)
pd.DataFrame(rows,columns='seed training model threshold bare slash query both catalog interaction recall'.split()).to_csv(w/'models.csv',index=False)
