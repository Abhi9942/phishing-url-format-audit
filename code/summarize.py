from pathlib import Path
import pandas as pd,numpy as np
for file,name in [('repeat.csv','fresh'),('results/e2_results.csv','archive')]:
 d=pd.read_csv(file)
 a=d[(d.subset=='all')&d.test.isin(['phiusiil','urlset'])]
 assert len(a)==50
 assert np.allclose(a.tp/(a.tp+a.fn),a.rec) and np.allclose(a.fp/(a.fp+a.tn),a.fpr)
 ks=['rec','fpr','roc','pr']
 a.groupby(['test','config'])[ks].agg(['mean','std']).to_csv(name+'_summary.csv')
 g=a.set_index(['config','test','seed'])[ks]
 z=pd.concat([(g.loc[c+'_aug']-g.loc[c]).assign(training=c) for c in ['combined','phiusiil']])
 z.to_csv(name+'_deltas.csv')
 z.groupby(['training','test'])[ks].agg(['mean','std','min','max']).to_csv(name+'_paired_summary.csv')
 if name=='fresh':
  v=d[d.test=='validation']
  assert len(v)==25 and v.fpr.max()<=.01
  v.to_csv('thresholds.csv',index=False)
  print(d[d.test=='phi_legit_suffix'].pivot_table(index='config',columns='subset',values='fpr').to_string())
  print(a.groupby(['config','test'])[ks].mean())
  d[d.test=='phi_legit_suffix'].groupby(['config','subset']).fpr.agg(['mean','std']).to_csv('edits.csv')
D=pd.read_csv('matched.csv')
assert len(D)==4387 and D.group.nunique()==3336
cols=['primary','phiusiil','combined','phiusiil_aug','combined_aug','stripped','root_normalized']
for group in [['source'],['kind'],['source','kind']]:
 D.groupby(group)[cols].agg(['size','sum','mean']).to_csv('_'.join(group)+'.csv')
D.groupby(['kind','group'])[cols].mean().groupby(level=0).mean().to_csv('equal_domain.csv')
