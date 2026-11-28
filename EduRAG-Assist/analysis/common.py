import gzip, json, os, numpy as np
from scipy.stats import wilcoxon
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
def _open(p):
    """Open a .jsonl file, or its .jsonl.gz version if only that exists (large files are stored compressed)."""
    if not os.path.exists(p) and os.path.exists(p + '.gz'):
        return gzip.open(p + '.gz', 'rt', encoding='utf-8')
    return open(p, encoding='utf-8')
def load(p, key=('qid', 'config', 'seed')):
    out = {}
    for l in _open(p):
        try: r = json.loads(l)
        except Exception: continue          # skip a truncated last line
        out[tuple(int(r[k]) if k == 'seed' else r[k] for k in key)] = r
    return out
def paired(Q, a, b, m, seed=0):
    """b - a on per-question means: n, mean, bootstrap 95% CI, Wilcoxon p."""
    qa = {q: np.mean(v) for q, v in Q[(a, m)].items()}; qb = {q: np.mean(v) for q, v in Q[(b, m)].items()}
    qs = [q for q in qa if q in qb]; d = np.array([qb[q] - qa[q] for q in qs], float)
    bs = d[np.random.default_rng(seed).integers(0, len(d), (10000, len(d)))].mean(1)
    p = wilcoxon(d[d != 0]).pvalue if np.any(d) else 1.0
    return len(d), d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5), p
