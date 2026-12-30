"""Count exact parsed-off suffix strings. No network, no disclosure of original URLs."""
import sys,re
from pathlib import Path
import numpy as np,pandas as pd
w=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
d=pd.read_pickle(w/'d')
# Same authority boundary as common.strip_path for benchmark URLs.
tail=d.url.str.replace(r'^(\w+://)?([^/?#]*)','',regex=True)
tests=['','/','?lang=en','/?lang=en','/v1.2/en-US/','/a;b','/a%20b?x=1&y=2','/catalog','/catalog?lang=en','?tag=red&tag=blue','/?tag=red&tag=blue','/reports/2025-07/data.json']
rows=[]
for seed in range(10):
 part=np.load(f'split_{seed}.npy')
 for src in ['P','U']:
  counts=tail[(part==0)&(d.source==src)].value_counts()
  rows.extend([seed,src,s or 'none',int(counts.get(s,0))] for s in tests)
df=pd.DataFrame(rows,columns='seed source suffix training_occurrences'.split())
df.to_csv(w/'coverage.csv',index=False)
print(df.groupby(['suffix','source']).training_occurrences.max().unstack())
