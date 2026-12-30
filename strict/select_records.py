"""Select public journal records independently of classifier outputs."""
from experiment import *
import json,csv
from urllib.parse import urlsplit
def allsites():
 d=load()
 return set(d.g)|set(d.site)
def select():
 seen=allsites();candidates=[];used=set()
 for j in range(5):
  for x in json.loads(Path('../cr%d.json'%j).read_bytes())['message']['items']:
   u=x.get('resource',{}).get('primary',{}).get('URL','')
   if not re.fullmatch(r'https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}/[^\s#]+',u) or not x.get('title'):continue
   if not re.fullmatch(r'10\.\d{4,9}/\S+',x['DOI']):continue
   site=canonical(u)
   if not site or site in seen or reg(u) in seen or site in ('plos.org','nature.com','frontiersin.org') or x['DOI'] in used:continue
   if re.search(r'(?i)(token=|password=|api_key=|auth=|@|\.pdf$)',u):continue
   candidates.append([j,u,x['DOI'],site,hashlib.sha256(x['title'][0].encode()).hexdigest()])
   used.add(x['DOI'])
 a=pd.DataFrame(candidates,columns=['batch','url','doi','site','title_digest'])
 a=a.groupby('site',sort=False).head(3)
 print(len(a),a.site.nunique(),a.url.str.contains(r'\?').sum())
 a.to_csv('candidates.csv',index=False)
if __name__=='__main__':select()
