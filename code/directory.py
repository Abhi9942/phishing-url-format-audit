import os
os.environ.update(FEATURES_DIR='src',PHIUSIIL='../PhiUSIIL_Phishing_URL_Dataset.csv',URLSET='../urlset.csv')
os.environ["TLDEXTRACT_CACHE"] = os.path.abspath("cache")
import argparse, random
from common import *
ap = argparse.ArgumentParser(); ap.add_argument('--seeds', type=int, nargs='+', default=[0, 1, 2, 3, 4])
ap.add_argument('--pool', default='synthetic', choices=['synthetic', 'urlset']); ap.add_argument('--out', default='e2_results.csv')
ap.add_argument('--configs', nargs='+', default=['phiusiil', 'urlset', 'combined', 'phiusiil_aug', 'combined_aug'])
a = ap.parse_args()
S = {'phi': load_phiusiil(), 'url': load_urlset()}
PT = None
MO = load_modern() if os.path.exists(MODERN) else None
TR = None
if False:   # independent legitimate source: ranked origins, stratified over rank bands (no paths)
    _t = pd.read_csv(TRANCO, header=None, names=['rank', 'd']).d.astype(str).tolist(); _r = random.Random(7); _s = []
    for lo, hi in [(0, 1000), (1000, 10000), (10000, 100000), (100000, len(_t))]: _s += _r.sample(_t[lo:hi], min(5000, hi - lo))
    TR = pd.DataFrame({'url': _s, 'y': 0}); TR['g'] = TR.url.map(reg)
print({k: len(v) for k, v in S.items()}, 'phishtank', None if PT is None else len(PT), 'modern', None if MO is None else len(MO))
CFG = {'phiusiil': ['phi'], 'urlset': ['url'], 'combined': ['phi', 'url'], 'phiusiil_aug': ['phi'], 'combined_aug': ['phi', 'url']}
def pool_urlset(df):  # real path strings from legit second-source training rows
    return [u.partition('/')[2] for u in df.url if u.count('/') >= 1 and u.partition('/')[2]]
def augment(urls, y, rng, pool):
    U, Y = list(urls), list(y)
    for u, l in zip(urls, y):
        if l == 0:
            p = ('/' + rng.choice(pool)) if pool else synthetic_path(rng); U.append(strip_path(u) + p); Y.append(0)
        elif has_path(u): U.append(strip_path(u)); Y.append(1)
    return U, np.array(Y)

import hashlib
rows=[]
seen=set()
for src in ['books','apis','python','self']:
 b=open(src+'.md','rb').read()
 print(src,hashlib.sha256(b).hexdigest())
 for link in re.findall(r'\]\((https://[^\s)]+)\)',b.decode()):
    u=link.split('#')[0]
    if u in seen or not host(u) or '@' in u or '.' not in host(u) or reg(u) in ['bit.ly','tinyurl.com','t.co','goo.gl']: continue
    seen.add(u)
    p=urlparse(u)
    kind='query' if p.query else 'path' if p.path not in ('','/') else 'slash' if p.path else 'bare'
    rows.append([src,u,reg(u),kind])
D=pd.DataFrame(rows,columns=['source','url','g','kind'])
D=D[~D.g.isin(set(S['phi'].g)|set(S['url'].g))].reset_index(drop=True)
print(pd.crosstab(D.source,D.kind),D.g.nunique())
D['id']=D.url.map(lambda x:hashlib.sha256(x.encode()).hexdigest())
D['group']=D.g.map(lambda x:hashlib.sha256(x.encode()).hexdigest())
def record(name,m,t):
 D[name]=(m.predict_proba(mat(D.url))[:,1]>=t).astype(int)
 print(name,t,D.groupby('kind')[name].agg(['sum','size','mean']))
 D.drop(columns=['url','g']).to_csv('directory.csv',index=False)
raw=pd.read_csv(PHIUSIIL).drop_duplicates('URL')
g=raw.Domain.to_numpy()
rest,te=next(GroupShuffleSplit(1,test_size=.2,random_state=42).split(g,groups=g))
i,j=next(GroupShuffleSplit(1,test_size=.2,random_state=17).split(rest,groups=g[rest]))
tr,va=rest[i],rest[j]
X=mat(S['phi'].url);y=S['phi'].y.to_numpy()
m=rf().fit(X[tr],y[tr]);t=pick(y[va],m.predict_proba(X[va])[:,1])
record('primary',m,t)
for seed in a.seeds:
    rng = random.Random(seed); sp = {k: split3(v.g.to_numpy(), seed) for k, v in S.items()}
    held = set(S['phi'].g.iloc[sp['phi'][2]]) | set(S['url'].g.iloc[sp['url'][2]])
    keep = {k: [ix[~S[k].g.iloc[ix].isin(held).to_numpy()] for ix in sp[k][:2]] for k in S}
    for cfg in a.configs:
        src = CFG[cfg]; aug = cfg.endswith('_aug')
        def build(part):
            U, Y = [], []
            for s in src:
                d = S[s].iloc[keep[s][part]]; U += list(d.url); Y += list(d.y)
            Y = np.array(Y)
            if aug:
                pool = pool_urlset(S['url'].iloc[keep['url'][0]][S['url'].iloc[keep['url'][0]].y == 0]) if a.pool == 'urlset' else None
                U, Y = augment(U, Y, rng, pool)
            return mat(U), Y
        Xtr, ytr = build(0); Xv, yv = build(1)
        m = rf().fit(Xtr, ytr); t = pick(yv, m.predict_proba(Xv)[:, 1])

        record(cfg,m,t)
