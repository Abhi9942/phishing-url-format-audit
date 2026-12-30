"""Validate deposited cross-file identities. Use --build to refresh validation_all.csv."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
def read(name):
 return pd.read_csv(name+'.csv')
s=read('scores')
v=read('thresholds')
assert len(v)==70 and (v.test=='validation').all()
assert np.allclose(v.thr,s[s.test=='validation'].thr)
a=read('paired_panel')
b=read('additional_thresholds')
m=read('models')
q=read('scheme')
assert (len(a),len(b),len(m),len(q))==(40,60,100,20)
idx=['seed','training','model']
for frame in [a,b,m,q]:
 assert not frame.duplicated(idx).any()
 assert frame.groupby(['training','model']).seed.nunique().eq(10).all()
for frame in [b,a[a.model!='aug']]:
 joined=frame.merge(m,on=idx,validate='one_to_one')
 assert len(joined)==len(frame)
 assert (joined.threshold_x-joined.threshold_y).abs().max()<0.000001
 if 'bare' in frame:
  for col in ['bare','slash','query','both','catalog','interaction']:
   assert np.allclose(joined[col+'_x'],joined[col+'_y']),col
  assert (joined.recall_x-joined.recall_y).abs().max()<.00501
for name,code in [('raw','M'),('aug','MA')]:
 rows=a[(a.training=='M')&(a.model==name)].sort_values('seed')
 scores=s[(s.test=='P')&(s.config==code)].sort_values('seed')
 assert np.allclose(rows.recall,100*scores.rec)
 assert np.allclose(rows.threshold,scores.thr)
 assert np.allclose(rows.validation_fpr,100*v[v.config==code].sort_values('seed').fpr)
assert a[a.model=='norm'][['flips_no_query','flips_query']].eq(0).all().all()
c=read('coverage')
assert len(c)==240 and not c.duplicated(['seed','source','suffix']).any()
for key in ['?tag=red&tag=blue','/?tag=red&tag=blue','/reports/2025-07/data.json']:
 z=c[c.suffix==key]
 assert len(z)==20 and z.training_occurrences.eq(0).all()
# Recover integer numerators for the original scheme-free CSV using shared validation sets.
den=v.set_index(['seed','config']).neg
allrows=[[i.seed,i.config,i.thr,i.neg,i.fp,100*i.fpr] for i in v.itertuples()]
for f in [a[a.model=='norm'],b,q]:
 for i in f.itertuples():
  n=int(den.loc[i.seed,i.training])
  fp=round(n*i.validation_fpr/100)
  assert n==getattr(i,'val_neg',n) and fp==getattr(i,'val_fp',fp)
  assert abs(i.validation_fpr-100*fp/n)<1e-8
  allrows.append([i.seed,i.training+'_'+i.model,i.threshold,n,fp,i.validation_fpr])
table=pd.DataFrame(allrows,columns='seed config threshold val_neg val_fp validation_fpr'.split()).sort_values(['config','seed']).reset_index(drop=True)
assert len(table)==170 and not table.duplicated(['seed','config']).any()
assert table.validation_fpr.between(0,1).all()
if '--build' in sys.argv:table.to_csv('validation_all.csv',index=False)
pd.testing.assert_frame_equal(table,read('validation_all'),check_exact=False,rtol=1e-10)
x=read('expanded')
assert len(x)==490 and np.allclose(100*x.alerts/x.n,x.percent)
u=read('unseen')
assert len(u)==70
for panel,metric,n in [('new','FPR',149),('earlier','recall',2173)]:
 t=u.merge(x[x.panel==panel],on=['seed','model'],validate='one_to_one')
 assert len(t)==70 and t.n.eq(n).all() and np.allclose(t[metric],t.percent)
assert np.allclose(u.balanced_accuracy,(100-u.FPR+u.recall)/2)
articles=pd.concat([read('query_verification'),read('checked2')]).query("outcome=='verified'")
assert articles.url.nunique()==articles.doi.nunique()==len(articles)==149
assert set(articles.url).isdisjoint(read('article_flags').url)
assert len(read('manifest'))==29
print('PASS: 170 operating points, 40 matched panels, 240 suffix counts, 490 external rows and 70 paired external results.')
