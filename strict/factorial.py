"""Exploratory interaction checks across query templates, no model fitting."""
from edits import *
d=load()
f=d[(np.load('split_0.npy')==2)&(d.source=='P')&(d.y==0)].drop_duplicates('block').sample(n=2000,random_state=713)
assert f.block.nunique()==2000
queries=['','?','?a','?a=','?a=1','?lang=en','?page=2','?item=42&sort=asc','?q=public%20records','?ref=homepage','?year=2026','?locale=en-US']
urls=f.url.map(strip_path)
X=matrices([u+p+q for q in queries for p in ['','/'] for u in urls])
B=np.tile(X[:len(f)],(2*len(queries),1))
out=[]
for c in cfgs:
 m,t=model(0,c);s=score(m,c,X,B).reshape(len(queries),2,len(f));del m
 flag=(s>=t).astype(int)
 for i,q in enumerate(queries):
  a,b=flag[i]
  diff=b-a
  out.append([c,q or 'none',len(a),a.sum(),b.sum(),(diff==1).sum(),(diff==-1).sum(),diff.mean(),diff.mean()-(flag[0,1]-flag[0,0]).mean(),(s[i,1]-s[i,0]).mean()])
pd.DataFrame(out,columns='config query n bare slash up down diff interaction score_diff'.split()).to_csv('factorial.csv',index=False)
