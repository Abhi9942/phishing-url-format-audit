"""Check public publisher landing pages listed by Crossref. No benchmark input."""
from html.parser import HTMLParser
from urllib.parse import urlsplit
import requests,datetime,hashlib,concurrent.futures,csv,time,re,collections
class Meta(HTMLParser):
 def __init__(self):super().__init__();self.tags={}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta':self.tags[(a.get('name') or a.get('property') or '').lower()]=a.get('content') or ''
def verify(row):
 u=row['url'];doi=row['doi'].lower().strip()
 assert re.fullmatch(r'https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}/[^\s#]+',u)
 result='unavailable';digest=''
 try:
  with requests.get(u,timeout=(5,10),allow_redirects=False,stream=True,headers={'User-Agent':'AcademicArticleMetadata/1.0'}) as r:
   if r.status_code==200 and 'text/html' in r.headers.get('Content-Type','').lower():
    head=b''
    for part in r.iter_content(16384):
     head+=part
     if b'</head>' in head.lower() or len(head)>500000:break
    m=Meta();m.feed(head.decode('utf8','replace'))
    digest=hashlib.sha256(head).hexdigest()
    ids=[m.tags.get(k,'').strip().lower().removeprefix('https://doi.org/').removeprefix('doi:').strip() for k in ['citation_doi','dc.identifier','dc.identifier.doi','prism.doi']]
    has_title=any(m.tags.get(k,'').strip() for k in ['citation_title','dc.title','og:title'])
    result='verified' if doi in ids and has_title else 'metadata_not_confirmed'
   else:result='not_html_200'
 except (requests.RequestException,ValueError,UnicodeError,AssertionError):pass
 return dict(row,outcome=result,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),response_digest=digest)
def same_site(rows):
 out=[]
 for r in rows:
  if out:time.sleep(1)
  out.append(verify(r))
 return out
if __name__=='__main__':
 groups=collections.defaultdict(list)
 for row in csv.DictReader(open('candidates.csv',encoding='utf8')):groups[row['site']].append(row)
 with concurrent.futures.ThreadPoolExecutor(6) as pool,open('verification.csv','w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(row)+['outcome','utc','response_digest']);w.writeheader()
  for rows in pool.map(same_site,groups.values()):w.writerows(rows);f.flush()
