from edits import *
import sys
w=Path(sys.argv[1])
d=pd.read_pickle(w/'d') if (w/'d').exists() else load()
for seed in range(10):
 f=d[(d.source=='P')&(d.y==0)&(np.load(f'split_{seed}.npy')==2)]
 b=np.random.default_rng(1000+seed).choice(f.url.values,2000,replace=False)
 B=matrices(b);Q=matrices([u+'?lang=en' for u in b])
 for c in ['P','PD']:
  m,t=model(seed,c);row=[]
  for cols in [[],[16,17],[14],[15],[14,15],[14,15,16,17]]:
   z=Q.copy();z[:,cols]=B[:,cols]
   row.append(sum(score(m,c,z,z)>=t))
  print(seed,c,*row,flush=True)
