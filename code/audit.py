"""Reconcile aggregate test records without loading or visiting any raw URLs."""
import pandas as pd,numpy as np
a=pd.read_csv('results/e2_results.csv')
b=pd.read_csv('replay.csv')
def main(x):
 return x.loc[(x.subset=='all') & x.test.isin(['phiusiil','urlset'])].set_index(['seed','config','test']).sort_index()
x,y=main(a),main(b)
assert len(x)==len(y)==50 and x.index.equals(y.index)
diff=(x[['n','neg','pos','tp','tn','fp','fn','thr','roc','pr']]-y[['n','neg','pos','tp','tn','fp','fn','thr','roc','pr']]).abs()
print('Maximum absolute differences',diff.max())
diff.to_csv('reconciliation.csv')
assert (diff[['n','neg','pos']]==0).all().all()
v=b[b.test=='validation']
assert len(v)==25 and v.fpr.max()<=.01
v.to_csv('replay_validation.csv',index=False)
d=pd.read_csv('ablation.csv')
k=d[d.seed>=0].set_index(['model','seed'])[['rec','fpr','roc','pr']]
p=k.loc['drop_four']-k.loc['full']
assert len(p)==10
p.to_csv('ablation_pairs.csv')
print(k.groupby(level=0).agg(['mean','std']),p.mean())
z=pd.read_csv('article_predictions.csv')
assert len(z)==26*136 and z.groupby(['seed','config']).doi.nunique().eq(136).all()
assert ((z.score>=z.threshold)==z.flag).all()
for tag,n in [('phi',235370),('url',95899)]:
 for seed in range(5):
  m=pd.read_csv(f'{tag}_{seed}.csv.gz')
  assert np.array_equal(m.row,np.arange(n))
  assert (m.partition=='test').sum()==y.loc[(seed,'phiusiil',{'phi':'phiusiil','url':'urlset'}[tag]),'n']
print('Audit completed')
