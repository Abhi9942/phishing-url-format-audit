from experiment import *
import requests
d=pd.read_pickle('d')
ex=set(d.g)|set(d.site)
rows=[]
for r in pd.read_csv('manifest.csv').itertuples():
 assert re.fullmatch('[0-9a-f]{40}',r.commit)
 b=requests.get('https://raw.githubusercontent.com/openphish/public_feed/'+r.commit+'/feed.txt',timeout=45).content
 assert hashlib.sha256(b).hexdigest()==r.sha256
 rows.extend((u,canonical(u),r.index) for u in b.decode().splitlines() if u.strip())
f=pd.DataFrame(rows,columns=['url','site','snapshot']).drop_duplicates('url')
f=f[(f.site!='')&~f.site.isin(ex)&~f.url.map(reg).isin(ex)]
assert len(f)==2258
f.to_csv('positive.csv',index=False)
