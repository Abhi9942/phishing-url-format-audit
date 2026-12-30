from edits import *
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import HashingVectorizer
import sys
w=Path(sys.argv[1])
d=pd.read_pickle(w/'d') if (w/'d').exists() else load()
def strip(u):return re.sub(r'^[A-Za-z][A-Za-z0-9+.\-]*://','',u)
p=d.source.eq('P').values;y=d.y.values
vec=HashingVectorizer(analyzer='char',ngram_range=(3,5),n_features=262144,dtype=np.float32)
C=vec.transform(d.url.map(strip))
out=[]
for seed in range(10):
 part=np.load(f'split_{seed}.npy')
 f=d[p&(part==2)&(y==0)]
 a=f.drop_duplicates('block').sample(2000,random_state=713).url
 Z=vec.transform([strip(u+s) for s in ['','/','?lang=en','/?lang=en','/catalog'] for u in a])
 for src in ['M','P']:
  tr,va,te=[np.flatnonzero((part==j)&(p if src=='P' else True)) for j in range(3)]
  m=LogisticRegression(solver='liblinear',random_state=42).fit(C[tr],y[tr])
  v=m.predict_proba(C[va])[:,1];t=pick(y[va],v)
  b,r,q,h,k=(m.predict_proba(Z)[:,1]>=t).reshape(5,-1).sum(1)/20
  j=te[p[te]&(y[te]==1)]
  out.append([seed,src,'scheme_free',t,b,r,q,h,k,h-q-r+b,100*(m.predict_proba(C[j])[:,1]>=t).mean(),100*(v[y[va]==0]>=t).mean()])
  pd.DataFrame(out,columns='seed training model threshold bare slash query both catalog interaction recall validation_fpr'.split()).to_csv(w/'scheme.csv',index=False)
  print(out[-1],flush=True)
