import pandas as pd,numpy as np
s=pd.read_csv('scores.csv');t=s[(s.test!='validation')&(s.config!='P_stripped')]
v=s[s.test=='validation'];assert len(v)==70 and v.fpr.max()<=.01
assert len(t)==140
for x in [s]:
 assert (x.n==x.tp+x.fp+x.tn+x.fn).all() and np.allclose(x.rec,x.tp/x.pos) and np.allclose(x.fpr,x.fp/x.neg)
k=['rec','fpr','roc','pr']
a=t.groupby(['test','config'])[k].agg(['mean','std'])
print(a.round(5).to_string());a.to_csv('main_summary.csv')
v.to_csv('thresholds.csv',index=False)
b=t.set_index(['config','test','seed'])[k]
z=pd.concat([(b.loc[x]-b.loc[y]).assign(pair=x+'-'+y) for x,y in [('MA','M'),('PA','P'),('PH','P'),('PD','P')]])
z.to_csv('pairs.csv');z.groupby(['pair','test'])[k].agg(['mean','std','min','max']).to_csv('paired_stats.csv')
print(z.groupby(['pair','test'])[k].agg(['mean','std']).round(5).to_string())
e=pd.read_csv('edits.csv');assert len(e)==630 and (e.base+e.up-e.down==e.alarms).all()
print(e.pivot_table(index='config',columns='suffix',values='rate').round(5).to_string())
print(v.groupby('config').fpr.agg(['min','max']))
print(t[(t.config=='M')&(t.seed==0)])
print(s[s.config=='P_stripped'].to_string())
print(e[(e.config=='M')&(e.seed==0)].to_string())
