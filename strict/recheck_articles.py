"""Recalculate the article-only test without directory or threat-feed inputs."""
from edits import *
a=pd.read_csv('article_flags.csv')
d=load()
assert not set(a.domain)&(set(d.g)|set(d.site))
assert (a.url.map(canonical)==a.domain).all()
x=matrices(a.url);h=matrices(a.url.map(strip_path))
for i in range(10):
 for c in cfgs:
  m,t=model(i,c)
  y=score(m,c,x,h)>=t
  assert np.array_equal(y,a[f'{i}_{c}'].to_numpy())
  del m
print('All 23,660 publisher decisions reproduced.')
