"""Shared helpers. Reuses the authors' own 28-feature extractor (features.py).
Paths can be overridden with environment variables."""
import os, sys, re, random
import numpy as np, pandas as pd, tldextract
from urllib.parse import urlparse
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import roc_curve, roc_auc_score, average_precision_score, confusion_matrix

sys.path.insert(0, os.environ.get('FEATURES_DIR', 'phishing-detector/src'))
from features import features_vector  # noqa: E402

PHIUSIIL = os.environ.get('PHIUSIIL', 'phishing-detector/data/PhiUSIIL_Phishing_URL_Dataset.csv')
URLSET = os.environ.get('URLSET', 'x/urlset.csv')
PHISHTANK = os.environ.get('PHISHTANK', 'phishtank.csv')
MODERN = os.environ.get('MODERN', 'modern.csv')   # produced by collect_modern.py
TRANCO = os.environ.get('TRANCO', 'tranco.csv')
MODEL = os.environ.get('FROZEN_MODEL', 'rf_model_evaluated.joblib')

_ex = tldextract.TLDExtract(suffix_list_urls=())
SUFFIXES = ['', '/', '/about', '/index.html', '/products/item?id=123']

def host(u):
    try: return urlparse(u if '://' in u else 'http://' + u).hostname or ''
    except ValueError: return ''
def reg(u):
    h = host(u); r = _ex(h); return (r.domain + '.' + r.suffix) if r.suffix else h
def origin(u):
    try:
        p = urlparse(u if '://' in u else 'http://' + u)
        return (f"{p.scheme}://{p.netloc}") if '://' in u else p.netloc
    except ValueError: return u
def has_path(u):
    """any slash or query after the host (matches the audit: a lone trailing slash counts)"""
    s = re.sub(r'^\w+://', '', u); return '/' in s or '?' in s
import functools
@functools.lru_cache(maxsize=None)
def _fv(u): return tuple(features_vector(u))
def mat(urls): return np.array([_fv(x) for x in urls], np.float32)

def pick(y, s, limit=.01):
    f, t, th = roc_curve(y, s, drop_intermediate=False); k = np.where(f <= limit)[0]
    return th[k[np.argmax(t[k])]]
def sc(y, s, t):
    tn, fp, fn, tp = confusion_matrix(y, s >= t, labels=[0, 1]).ravel()
    out = dict(thr=float(t), n=len(y), pos=int(tp + fn), neg=int(tn + fp), tp=int(tp), fp=int(fp), fn=int(fn), tn=int(tn),
               rec=tp / max(tp + fn, 1), fnr=fn / max(tp + fn, 1), fpr=fp / max(fp + tn, 1),
               prec=tp / max(tp + fp, 1), f1=2 * tp / max(2 * tp + fp + fn, 1))
    if len(set(y)) == 2: out.update(roc=roc_auc_score(y, s), pr=average_precision_score(y, s))
    return out
def rf(): return RandomForestClassifier(100, min_samples_leaf=2, max_features='sqrt', random_state=42, n_jobs=-1)

# ---- loaders: each returns DataFrame[url, y, g]  (y: 1 = phishing) ----
def _fin(df):
    df = df.drop_duplicates('url').reset_index(drop=True); df['g'] = df.url.map(reg); return df
def load_phiusiil():
    d = pd.read_csv(PHIUSIIL).drop_duplicates('URL').reset_index(drop=True)
    return _fin(pd.DataFrame({'url': d.URL.astype(str), 'y': (d.label == 0).astype(int)}))
def load_urlset():
    u = pd.read_csv(URLSET, encoding='latin-1', on_bad_lines='skip', low_memory=False, usecols=['domain', 'label']).dropna()
    u = u[u.label.isin([0, 1, '0', '1', '0.0', '1.0'])]
    u = pd.DataFrame({'url': u.domain.astype(str), 'y': u.label.astype(float).astype(int)})
    return _fin(u[u.url.map(host) != ''])
def load_phishtank():
    p = pd.read_csv(PHISHTANK); return _fin(pd.DataFrame({'url': p.url.astype(str), 'y': 1}))
def load_modern():
    """modern.csv columns: url,label(1=phishing),source,collected_at"""
    m = pd.read_csv(MODERN)
    df = pd.DataFrame({'url': m.url.astype(str), 'y': m.label.astype(int), 'source': m.source, 'date': m.collected_at})
    return _fin(df)

def split3(g, seed):
    """test = 20% of groups; of the remainder, 20% of groups are validation. Returns (train, val, test) index arrays."""
    rest, te = next(GroupShuffleSplit(1, test_size=.2, random_state=seed).split(g, groups=g))
    i, j = next(GroupShuffleSplit(1, test_size=.2, random_state=seed + 100).split(rest, groups=g[rest]))
    return rest[i], rest[j], te

def unseen(df, used_groups): return ~df.g.isin(used_groups).to_numpy()

# ---- counterfactual formatting ----
# no word from the extractor's suspicious-keyword list, so augmentation cannot teach keyword absence
_WORDS = 'about contact products item news blog help store category search index home page view docs download cart order profile settings terms privacy careers team press events gallery shop service'.split()
def synthetic_path(rng):
    if rng.random() < .15: return '/'
    segs = [rng.choice(_WORDS) for _ in range(rng.choice([1, 1, 2, 3]))]
    if rng.random() < .3: segs.append(str(rng.randint(1, 99999)))
    p = '/' + '/'.join(segs)
    r = rng.random()
    if r < .25: p += rng.choice(['.html', '.php', '.aspx'])
    elif r < .45: p += '?id=' + str(rng.randint(1, 9999))
    elif r < .55: p += '/'
    return p
def strip_path(u):
    m = re.match(r'^(\w+://)?([^/?#]*)', u); return m.group(0)
