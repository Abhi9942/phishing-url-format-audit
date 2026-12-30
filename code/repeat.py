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
rows = []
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
        used = set(np.concatenate([S[s].g.iloc[np.concatenate(keep[s])].to_numpy() for s in src]))
        def ev(name, df, fixed=None):
            df = df[unseen(df, used)]
            if not len(df): return
            s = m.predict_proba(mat(df.url))[:, 1]; hp = df.url.map(has_path).to_numpy(); y = df.y.to_numpy()
            for part, k in [('all', np.ones(len(df), bool)), ('has_path', hp), ('no_path', ~hp)]:
                if k.sum() == 0: continue
                yy = y[k]; r = sc(yy, s[k], t) if len(set(yy)) == 2 else dict(n=int(k.sum()), rec=float((s[k][yy == 1] >= t).mean()) if yy.sum() else np.nan, fpr=float((s[k][yy == 0] >= t).mean()) if (yy == 0).sum() else np.nan)
                rows.append(dict(seed=seed, config=cfg, test=name, subset=part, **r))
        for nm, df, ix in [('phiusiil', S['phi'], sp['phi'][2]), ('urlset', S['url'], sp['url'][2])]:
            ev(nm, df.iloc[ix])
        if PT is not None: ev('phishtank', PT)
        if MO is not None:
            ev('modern', MO)
            ph = MO[MO.y == 1]
            for srcname, d in ph.groupby('source'): ev('modern_phish_' + srcname, d)
        if TR is not None:
            T = TR[unseen(TR, used)]
            for suf in ['','/','?lang=en','/a;b','/v1.2/en-US/','/a%20b?x=1&y=2']:
                s = m.predict_proba(mat([u + suf for u in T.url]))[:, 1]
                rows.append(dict(seed=seed, config=cfg, test='tranco_origin_suffix', subset=suf or 'none', n=len(T), fpr=float((s >= t).mean())))
        # suffix counterfactual on legit PhiUSIIL test origins
        L = S['phi'].iloc[sp['phi'][2]]; L = L[(L.y == 0) & unseen(L, used)]
        for suf in ['','/','?lang=en','/a;b','/v1.2/en-US/','/a%20b?x=1&y=2']:
            s = m.predict_proba(mat([strip_path(u) + suf for u in L.url]))[:, 1]
            rows.append(dict(seed=seed, config=cfg, test='phi_legit_suffix', subset=suf or 'none', n=len(L), fpr=float((s >= t).mean())))
        v=sc(yv,m.predict_proba(Xv)[:,1],t)
        rows.append(dict(seed=seed,config=cfg,test='validation',subset='all',**v))
        print(seed,cfg,t,v['fpr'],flush=True)
        import common
        if aug: common._fv.cache_clear()
        pd.DataFrame(rows).to_csv(a.out, index=False)
R = pd.DataFrame(rows)
print(R.groupby(['config', 'test', 'subset'])[['rec', 'fpr', 'roc', 'pr']].mean().round(3).to_string())
