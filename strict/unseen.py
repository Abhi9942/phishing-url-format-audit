import pandas as pd
from pathlib import Path
w=Path('.')
a=pd.read_csv(w/'expanded.csv')
q=pd.concat([pd.read_csv(w/f) for f in ['query_verification.csv','checked2.csv']]).query("outcome=='verified'")
f=pd.read_csv(w/'positive.csv')
assert not set(q.site)&set(f.site)
assert q.url.nunique()==q.doi.nunique()==149
b=a.pivot(index=['seed','model'],columns='panel',values='percent')[['new','earlier']].rename(columns={'new':'FPR','earlier':'recall'})
b['balanced_accuracy']=(100-b.FPR+b.recall)/2
b.to_csv(w/'unseen.csv')
print(b.groupby('model').agg(['mean','std']).round(2))
print(set(pd.read_csv('article_flags.csv').domain)&set(f.site))
