"""
URL feature extraction (single source of truth).

The SAME function is used for training, for the Flask API and for tests, so the
model never sees a feature at prediction time that it did not see in training.
Only the URL string is needed -> works instantly in a browser extension with no
page download.
"""
import math
import re
from urllib.parse import urlparse

FEATURE_NAMES = [
    "url_length", "domain_length", "path_length", "query_length",
    "num_dots", "num_subdomains", "tld_length", "path_depth",
    "num_hyphens_domain", "num_hyphens_url", "num_digits", "digit_ratio",
    "num_letters", "letter_ratio", "num_special", "special_ratio",
    "num_equals", "num_qmark", "num_amp", "num_at", "num_percent",
    "has_ip", "has_port", "domain_entropy",
    "max_digit_run", "suspicious_kw", "is_shortener", "has_double_slash_path",
]

SUSPICIOUS_KEYWORDS = [
    "login", "signin", "verify", "secure", "account", "update", "bank",
    "paypal", "confirm", "password", "wallet", "billing", "support",
    "webscr", "ebay", "amazon", "apple", "microsoft", "invoice", "suspend",
]
SHORTENERS = {
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly",
    "rebrand.ly", "cutt.ly", "shorturl.at", "tiny.cc",
}
_IP_RE = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def _entropy(s: str) -> float:
    if not s:
        return 0.0
    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1
    n = len(s)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def normalize_url(url: str) -> str:
    url = (url or "").strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    return url


def extract_features(url: str) -> dict:
    url = normalize_url(url)
    try:
        p = urlparse(url)
        host = (p.hostname or "").lower()
        port = p.port
    except ValueError:
        p = urlparse("http://invalid")
        host, port = "", None

    # Canonical form: no scheme, no leading "www." (in PhiUSIIL every non-www /
    # http URL is phishing, a dataset artefact that made popular sites like
    # chatgpt.com look malicious). Features are measured on this form only.
    host_c = host[4:] if host.startswith("www.") else host
    rest = p.path + (("?" + p.query) if p.query else "")
    url = host_c + (f":{port}" if port else "") + rest
    n = max(len(url), 1)
    letters = sum(c.isalpha() for c in url)
    digits = sum(c.isdigit() for c in url)
    special = sum(not c.isalnum() for c in url)
    host = host_c
    parts = host.split(".") if host else []
    is_ip = bool(_IP_RE.match(host))
    runs = re.findall(r"\d+", url)

    reg_domain = ".".join(parts[-2:]) if len(parts) >= 2 else host
    path_parts = [x for x in p.path.split("/") if x]
    kw_text = (host + p.path + p.query).lower()

    return {
        "url_length": len(url),
        "domain_length": len(host),
        "path_length": len(p.path),
        "query_length": len(p.query),
        "num_dots": url.count("."),
        "num_subdomains": 0 if is_ip else max(len(parts) - 2, 0),
        "tld_length": 0 if is_ip or not parts else len(parts[-1]),
        "path_depth": len(path_parts),
        "num_hyphens_domain": host.count("-"),
        "num_hyphens_url": url.count("-"),
        "num_digits": digits,
        "digit_ratio": digits / n,
        "num_letters": letters,
        "letter_ratio": letters / n,
        "num_special": special,
        "special_ratio": special / n,
        "num_equals": url.count("="),
        "num_qmark": url.count("?"),
        "num_amp": url.count("&"),
        "num_at": url.count("@"),
        "num_percent": len(re.findall(r"%[0-9a-fA-F]{2}", url)),
        "has_ip": int(is_ip),
        "has_port": int(port is not None),
        "domain_entropy": _entropy(host),
        "max_digit_run": max((len(r) for r in runs), default=0),
        "suspicious_kw": sum(k in kw_text for k in SUSPICIOUS_KEYWORDS),
        "is_shortener": int(reg_domain in SHORTENERS),
        "has_double_slash_path": int("//" in p.path),
    }


def features_vector(url: str):
    f = extract_features(url)
    return [f[k] for k in FEATURE_NAMES]
