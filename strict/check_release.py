"""Verify the deposited analysis without URLs, trained models or internet access."""
import pandas as pd,numpy as np
s=pd.read_csv('scores.csv')
x=s[~s.config.eq('P_stripped')].copy()
assert x.shape[0]==210 and x.groupby(['seed','config']).test.nunique().eq(3).all()
assert x.groupby(['seed','config']).thr.nunique().eq(1).all()
assert x.loc[x.test=='validation','fpr'].le(.01).all()
assert (s.n==s.tp+s.fp+s.tn+s.fn).all()
assert np.allclose(s.rec,s.tp/s.pos) and np.allclose(s.fpr,s.fp/s.neg)
o=pd.read_csv('overlap.csv')
assert len(o)==40 and not o[['train_val','train_test','val_test']].to_numpy().any()
for seed in range(10):
 a=np.load('split_%d.npy'%seed,allow_pickle=False)
 assert np.array_equal(np.bincount(a),o[(o.seed==seed)&(o.rule=='url')][['train','val','test']].values[0])
 for k,source in enumerate(['P','U']):
  z=a[:235370] if k==0 else a[235370:]
  assert x[(x.seed==seed)&(x.test==source)].n.eq((z==2).sum()).all()
q=pd.read_csv('edits.csv')
assert len(q)==630 and (q.alarms==q.base+q.up-q.down).all()
assert (q[q.config=='PH'][['up','down']]==0).all().all()
a=pd.read_csv('article_flags.csv')
assert len(a)==338 and a.domain.nunique()==153 and a.url.is_unique
b=pd.read_csv('external.csv')
r=b[(b.level=='set')&(b.source=='article')&(b.kind=='all')]
assert len(r)==70 and all(a[f'{i.seed}_{i.config}'].sum()==i.alerts for i in r.itertuples())
assert len(pd.read_csv('bootstrap.csv'))==47
x['macro_f1']=(x.f1+2*x.tn/(2*x.tn+x.fp+x.fn))/2
x[x.test!='validation'].groupby(['test','config']).macro_f1.agg(['mean','std']).to_csv('macro_f1.csv')
print('PASS: 70 fits, 140 test results, 10 split manifests, 630 edit rows and 338 publisher records.')
