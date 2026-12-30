from edits import *
import sys
w=Path(sys.argv[1])
q=pd.concat([pd.read_csv(w/'query_verification.csv'),pd.read_csv(w/'checked2.csv')],ignore_index=True).query("outcome=='verified'")
f=pd.read_csv(w/'positive.csv')
old=pd.read_csv('article_flags.csv').query("kind=='query'").rename(columns={'domain':'site'})
assert set(q.url).isdisjoint(old.url)
print(len(q),q.site.nunique(),q.site.value_counts().head())
out=[]
z=matrices(list(q.url)+list(f.url))
for seed in range(10):
 for c in ['P','PD','PH','U','M','PA','MA']:
  m,t=model(seed,c)
  if c=='PH':base=matrices([strip_path(u) for u in list(q.url)+list(f.url)])
  flags=score(m,c,z,base if c=='PH' else z)>=t
  q['flag']=flags[:len(q)];f['flag']=flags[len(q):]
  old['flag']=old[f'{seed}_{c}']
  pooled=pd.concat([q,old])
  for label,a in [('new',q),('general',q[~q.batch.str.startswith('q10.')]),('targeted',q[q.batch.str.startswith('q10.')]),('all',pooled),('nonPLOS',pooled[pooled.site!='plos.org']),('feed',f),('earlier',f[f.snapshot!=0])]:
   out.append([seed,c,label,len(a),a.site.nunique(),a.flag.sum(),100*a.flag.mean(),100*a.groupby('site').flag.mean().mean()])
a=pd.DataFrame(out,columns='seed model panel n domains alerts percent domain_mean'.split())
a.to_csv(w/'expanded.csv',index=False)
print(a.groupby(['panel','model']).percent.mean().unstack().round(2))
