"""Table 11: Vanilla RAG and EduRAG-Assist with four small language models on SQuAD 2.0, HotpotQA and TriviaQA."""
import ast, glob, json, os, numpy as np, pandas as pd
from scipy.stats import wilcoxon
from common import RES, _open
from refilter import refilter
from scoring import score
rows = []
for f in sorted([x[:-3] for x in glob.glob(f'{RES}/slm/*__slm_*.jsonl.gz')]):
    ds, model = os.path.basename(f)[:-6].split('__slm_')
    for l in _open(f):
        try: r = json.loads(l)
        except Exception: continue
        g = r['gold']; g = ast.literal_eval(g) if isinstance(g, str) and g.startswith('[') else g; g = g if isinstance(g, list) else [g]
        fin, kept = refilter(r); expl = [s for _, s, h in kept if not h]
        rows.append(dict(ds=ds, model=model, config=r['config'], seed=int(r['seed']), qid=r['qid'], f1=score(r['raw_answer'], g)[0],
                         claims=len(r['pre_claims']), zero=float(len(r['pre_claims']) == 0), removed=float(not expl),
                         sup=np.mean(expl) if expl else np.nan))
d = pd.DataFrame(rows)
t = d.groupby(['ds', 'model', 'config']).agg(n=('qid', 'size'), f1=('f1', 'mean'), claims=('claims', 'mean'),
                                              zero=('zero', 'mean'), removed=('removed', 'mean'), sup=('sup', 'mean')).round(3)
print(t.to_string())
print('\nEduRAG-Assist minus Vanilla RAG (per-question means; Wilcoxon)')
for (ds, m), x in d.groupby(['ds', 'model']):
    q = x.groupby(['config', 'qid'])[['f1', 'sup']].mean()
    for k in ('f1', 'sup'):
        dd = (q.loc['full'][k] - q.loc['vanilla'][k]).dropna()
        print(f'  {ds:9s} {m:18s} {k:3s} {dd.mean():+.3f} p={wilcoxon(dd[dd != 0]).pvalue:.2g}')
