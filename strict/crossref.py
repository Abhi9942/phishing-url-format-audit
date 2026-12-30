import requests,pathlib,time
for j in range(5):
 u='https://api.crossref.org/works'
 try:
  r=requests.get(u,params={'filter':'type:journal-article,from-pub-date:2025-01-01,until-pub-date:2026-12-01','rows':1000,'offset':j*1000,'sort':'published','order':'desc','select':'DOI,resource,title,published'},timeout=55)
  print(j,r.status_code,len(r.content),flush=True)
  if not r.ok:print(r.text[:300]);break
  if r.ok:pathlib.Path(f'../cr{j}.json').write_bytes(r.content)
 except Exception as e:print(str(e)[:100])
 time.sleep(2)
