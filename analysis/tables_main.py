"""Tables 3, 4 and 6: accuracy, retrieval, and grounding of the delivered explanation sentences.
Usage: python analysis/tables_main.py tqa|sciq"""
import sys, collections, numpy as np
from common import RES, load, paired
from refilter import refilter
D = sys.argv[1] if len(sys.argv) > 1 else 'tqa'
M = load(f'{RES}/main/{D}__main.jsonl'); I = load(f'{RES}/main/{D}__indep.jsonl')
CFG = ['vanilla', 'full', 'full_minus_mmr', 'full_minus_ver', 'full_minus_cit', 'plus_mmr', 'plus_ver', 'plus_cit']
T = collections.defaultdict(lambda: collections.defaultdict(list)); Q = collections.defaultdict(lambda: collections.defaultdict(list))
S = collections.defaultdict(lambda: collections.defaultdict(list))
def add(c, q, m, v): T[c][m].append(float(v)); Q[(c, m)][q].append(float(v))
for k, r in M.items():
    q, c, s = k
    fin, kept = refilter(r)
    expl = [(t, sp) for t, sp, h in kept if not h]          # explanation sentences = everything after the answer line
    S[c][s].append(float(r['accuracy']))
    add(c, q, 'acc', r['accuracy']); add(c, q, 'hit', r['gold_hit_at_k']); add(c, q, 'div', r['diversity'])
    add(c, q, 'removed', len(expl) == 0); add(c, q, 'warn', fin.startswith('[Warning'))
    if not expl: continue
    add(c, q, 'ver', np.mean([sp for _, sp in expl]))
    ir = I.get(k)
    if not ir: continue
    texts = {t for t, _ in expl}
    ic = [x for x in ir['claims'] if x['claim'] in texts]
    if ic:
        add(c, q, 'nli2', np.mean([bool(x['nli2_supported']) for x in ic]))
        j = [x['judge_supported'] for x in ic if x.get('judge_supported') is not None]
        if j: add(c, q, 'judge', np.mean(j))
    if ir.get('nli2_citation_correctness') is not None: add(c, q, 'cit_nli2', ir['nli2_citation_correctness'])
    if ir.get('judge_citation_correctness') is not None: add(c, q, 'cit_judge', ir['judge_citation_correctness'])
print(f'# {D}: per-configuration means (removed/warn as shares; grounding over delivered explanation sentences)')
for c in CFG:
    sd = np.std([np.mean(v) for v in S[c].values()], ddof=1)
    print(f'{c:15s} acc={np.mean(T[c]["acc"]):.3f}±{sd:.3f}', ' '.join(f'{m}={np.mean(T[c][m]):.3f}' for m in
          ['hit', 'div', 'removed', 'warn', 'ver', 'nli2', 'judge', 'cit_nli2', 'cit_judge'] if T[c][m]))
print('\n# paired comparisons (Table 6)')
for a, b, m in [('vanilla', 'full', 'acc'), ('vanilla', 'full', 'nli2'), ('vanilla', 'full', 'judge'),
                ('full_minus_ver', 'full', 'nli2'), ('full_minus_ver', 'full', 'judge'), ('full_minus_ver', 'full', 'removed'),
                ('full_minus_mmr', 'full', 'hit'), ('full_minus_mmr', 'full', 'div')]:
    n, d, lo, hi, p = paired(Q, a, b, m); print(f'{b} - {a} [{m}] n={n} {d:+.3f} [{lo:+.3f}, {hi:+.3f}] p={p:.2g}')
rows = [x for r in I.values() for x in r['claims']]
from sklearn.metrics import cohen_kappa_score
P = np.array([x['primary_supported'] for x in rows], bool); N2 = np.array([x['nli2_supported'] for x in rows], bool)
J = np.array([x.get('judge_supported') for x in rows], dtype=object); m = J != None; Jb = J[m].astype(bool)
print(f'\n# evaluator agreement on {len(rows)} claims')
print(f'verifier-RoBERTa {(P == N2).mean():.3f} kappa={cohen_kappa_score(P, N2):.2f} | verifier-judge {(P[m] == Jb).mean():.3f} '
      f'kappa={cohen_kappa_score(P[m], Jb):.2f} | RoBERTa-judge {(N2[m] == Jb).mean():.3f} kappa={cohen_kappa_score(N2[m], Jb):.2f}')
