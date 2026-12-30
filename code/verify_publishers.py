"""Verify public journal links. Only allow the three named HTTPS publishers."""
import requests,re,time,csv,hashlib,datetime,concurrent.futures
from urllib.parse import urljoin,urlsplit
from html.parser import HTMLParser
class Metadata(HTMLParser):
 def __init__(self):
  super().__init__();self.meta={};self.href=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta':self.meta[a.get('name','').lower()]=a.get('content','')
  if tag=='a' and a.get('href'):self.href.append(a['href'])
def parse(r):
 p=Metadata();p.feed(r.content.decode('utf8','replace'));return p
def series(x):
 src,root,n,pattern,prefix=x
 seen=set();s=requests.Session()
 def fetch(url):
  time.sleep(1)
  try:
   current=url
   for _ in range(6):
    r=s.get(current,allow_redirects=False,timeout=20)
    if not r.is_redirect:break
    current=urljoin(current,r.headers['Location'])
    if urlsplit(current).scheme!='https' or urlsplit(current).hostname not in {urlsplit(url).hostname,'idp.nature.com' if src=='Nature' else urlsplit(url).hostname}:return
   if urlsplit(r.url).hostname!=urlsplit(url).hostname:return
   if r.status_code==200 and 'text/html' in r.headers.get('Content-Type',''):return r
  except requests.RequestException:pass
 with open(src+'.csv','w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(['index','url','doi','utc','index_sha256','page_sha256','outcome'])
  for j in range(1,n+1):
   index=root+('' if j==1 else '?page='+str(j))
   r=fetch(index)
   if r is None:print('index failed',index,flush=True);continue
   for a in parse(r).href:
    u=urljoin(index,a);m=re.fullmatch(pattern,u)
    if not m or u in seen:continue
    seen.add(u);doi=prefix+m[1];z=fetch(u);out='unavailable'
    if z is not None:
     meta=parse(z).meta;out='verified' if meta.get('citation_doi','').strip().lower()==doi.lower() and meta.get('citation_title','').strip() else 'metadata mismatch'
    w.writerow([index,u,doi,datetime.datetime.now(datetime.timezone.utc).isoformat(),hashlib.sha256(r.content).hexdigest(),hashlib.sha256(z.content).hexdigest() if z is not None else '',out]);f.flush()
   print(src,j,len(seen),flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  sources=[('PLOS','https://journals.plos.org/plosone/browse',6,r'https://journals\.plos\.org/plosone/article\?id=(10\.1371/journal\.pone\.\d+)',''),('Nature','https://www.nature.com/srep/articles',2,r'https://www\.nature\.com/articles/(s41598-[\w-]+)','10.1038/'),('Frontiers','https://www.frontiersin.org/journals/public-health/articles',1,r'https://www\.frontiersin\.org/journals/public-health/articles/(10\.3389/fpubh\.[\d.]+)/full','')]
  import sys
  list(pool.map(series,[item for item in sources if len(sys.argv)==1 or item[0] in sys.argv]))
