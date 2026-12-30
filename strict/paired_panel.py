"""Run from strict/ after experiment.py and pre.py .  Outputs use percentages."""
from edits import *
import sys
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.pipeline import make_pipeline
w=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
d=pd.read_pickle(w/'d')
X=np.load(w/'x.npy')
p=d.source.eq('P').values
y=d.y.values
def norm(u):
 return re.sub(r'^((?:[A-Za-z]+://)?[^/?#]+)/(?=[?#]|$)',r'\1',u)
def cohorts(seed):
 part=np.load(f'split_{seed}.npy')
 f=d[p&(part==2)&(y==0)]
 a=f.drop_duplicates('block').sample(2000,random_state=713)
 assert a.block.nunique()==2000
 return part,a.url
def measure(m,x,va,threshold=None):
 v=m.predict_proba(x[va])[:,1]
 t=pick(y[va],v) if threshold is None else threshold
 neg=v[y[va]==0]
 fp=int((neg>=t).sum())
 assert fp/len(neg)<=.01
 return [t,len(neg),fp,100*fp/len(neg)]
def run():
 # Standard panel followed by three additional structural probes fixed before scoring.
 suffixes=['','/','?lang=en','/?lang=en','/catalog','?tag=red&tag=blue','/?tag=red&tag=blue','/reports/2025-07/data.json']
 out=[]
 N=X.copy()
 r=d.url.map(norm);i=r!=d.url;N[i]=matrices(r[i])
 for seed in range(10):
  part,a=cohorts(seed)
  L=[u+s for s in suffixes for u in a]
  Z=matrices(L);R=matrices(list(map(norm,L)))
  for src in ['M','P']:
   tr,va,te=[np.flatnonzero((part==j)&(p if src=='P' else True)) for j in range(3)]
   for name in (['raw','norm','aug'] if src=='M' else ['norm']):
    if name=='norm':
     m=rf().fit(N[tr],y[tr]);m.n_jobs=1;t=None;x=N;z=R
    else:
     m,t=model(seed,'MA' if name=='aug' else 'M');x=X;z=Z
    vals=measure(m,x,va,t)
    flags=(m.predict_proba(z)[:,1]>=vals[0]).reshape(len(suffixes),-1)
    if name=='norm':
     for i,j in [(0,1),(2,3),(5,6)]:assert np.array_equal(flags[i],flags[j])
    j=te[p[te]&(y[te]==1)]
    recall=100*(m.predict_proba(x[j])[:,1]>=vals[0]).mean()
    b,r,q,h,k,ta,tb,js=flags.sum(1)/20
    out.append([seed,src,name,*vals,b,r,q,h,k,h-q-r+b,recall,ta,tb,js,100*(flags[0]!=flags[1]).mean(),100*(flags[2]!=flags[3]).mean()])
    pd.DataFrame(out,columns='seed training model threshold val_neg val_fp validation_fpr bare slash query both catalog interaction recall repeated_key slash_repeated_key json_path flips_no_query flips_query'.split()).to_csv(w/'paired_panel.csv',index=False)
    print(seed,src,name,flush=True)
if __name__=='__main__':run()

