"""Table 5: one-factor-at-a-time sensitivity on the first 200 TQA questions (seeds 1-3)."""
import glob, os, collections, numpy as np
from common import RES, load
from refilter import refilter
TAGS = ['default', 'lam0.3', 'lam0.5', 'lam0.9', 'tau0.3', 'tau0.7', 'k3', 'k10', 'pool10', 'pool40']
for tag in TAGS:
    M = load(f'{RES}/sens/tqa__{tag}.jsonl')
    out = []
    for cfg in ('vanilla', 'full'):
        acc = collections.defaultdict(list); hit, div, rem = [], [], []
        for (q, c, s), r in M.items():
            if c != cfg: continue
            fin, kept = refilter(r)
            acc[s].append(float(r['accuracy'])); hit.append(float(r['gold_hit_at_k'])); div.append(float(r['diversity']))
            rem.append(float(not [1 for _, _, h in kept if not h]))
        a = [np.mean(v) for v in acc.values()]
        out.append(f'{cfg}: acc={np.mean(a):.3f}±{np.std(a, ddof=1):.3f} hit={np.mean(hit):.3f} div={np.mean(div):.3f} removed={100*np.mean(rem):.1f}%')
    print(f'{tag:8s} | ' + ' | '.join(out))
