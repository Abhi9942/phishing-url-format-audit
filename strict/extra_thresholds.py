"""Additional validation thresholds on identical training and validation rows."""
from paired_panel import *
vec=HashingVectorizer(analyzer='char',ngram_range=(3,5),n_features=262144,dtype=np.float32)
C=vec.transform(d.url)
out=[]
for seed in range(10):
 part,a=cohorts(seed)
 for src in ['M','P']:
  tr,va=[np.flatnonzero((part==j)&(p if src=='P' else True)) for j in range(2)]
  for name,m,x in [('logit',make_pipeline(StandardScaler(),LogisticRegression(max_iter=500)),X),('boost',HistGradientBoostingClassifier(early_stopping=False,random_state=42),X),('char',LogisticRegression(solver='liblinear',random_state=42),C)]:
   m.fit(x[tr],y[tr])
   out.append([seed,src,name,*measure(m,x,va)])
   pd.DataFrame(out,columns='seed training model threshold val_neg val_fp validation_fpr'.split()).to_csv(w/'additional_thresholds.csv',index=False)
   print(seed,src,name,flush=True)
