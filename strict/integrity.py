from experiment import *
d=load()
# Check every source independently against the saved global manifests.
t=pd.read_csv('scores.csv')
r=[]
s=d.url.map(strip_path);same=(s.map(canonical)==d.site)
print('origin group discrepancies',sum(~same))
for seed in range(10):
 m=np.load(f'split_{seed}.npy')
 assert len(d)==len(m) and set(m)=={0,1,2}
 for key in ['g','block','site','url']:
  assert pd.DataFrame({'key':d[key],'part':m}).groupby('key').part.nunique().max()==1
 for src in ['P','U']:
  for k in range(3):
   z=d[(d.source==src)&(m==k)]
   r.append([seed,src,k,len(z),z.block.nunique(),int(z.y.sum())])
   if k==2:
    a=t[(t.seed==seed)&(t.test==src)]
    assert len(a)>=7 and (a.pos==z.y.sum()).all() and (a.n==len(z)).all()
 print(seed,'passed',flush=True)
pd.DataFrame(r,columns='seed source partition n domains positive'.split()).to_csv('source_partition.csv',index=False)
