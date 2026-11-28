"""Table 7: EduRAG-Assist, Vanilla RAG and five re-implemented methods on 200 SQuAD 2.0 questions (seeds 1-3)."""
import ast, json, collections, numpy as np, pandas as pd
from scipy.stats import wilcoxon
from common import RES, _open
from refilter import refilter
from scoring import score
def golds(g):
    g = ast.literal_eval(g) if isinstance(g, str) and g.startswith('[') else g
    return g if isinstance(g, list) else [g]
rows, G = [], {}
for l in _open(f'{RES}/slm/squad2__slm_llama3_2_3b.jsonl'):
    r = json.loads(l); G[r['qid']] = golds(r['gold'])
    fin, kept = refilter(r); delivered = [s for _, s, h in kept]   # all delivered sentences, as for the baselines
    F, E, L = score(r['raw_answer'], G[r['qid']])          # the answer line is never removed, so it equals the raw first line
    rows.append(dict(method='Vanilla RAG' if r['config'] == 'vanilla' else 'EduRAG-Assist', seed=int(r['seed']), qid=r['qid'],
                     f1=F, em=E, rl=L, sup=np.mean(delivered) if delivered else np.nan, calls=1.0))
for l in _open(f'{RES}/base/squad2__baselines.jsonl'):
    r = json.loads(l)
    F, E, L = score(r['answer'], G[r['qid']])
    sup = r.get('supported_share'); sup = np.nan if sup in (None, 'None') else float(sup)
    rows.append(dict(method={'self_rag': 'Self-RAG*', 'crag': 'CRAG*', 'flare': 'FLARE*', 'adaptive': 'Adaptive-RAG*',
                             'hirag': 'HiRAG*', 'vanilla': 'Vanilla (baseline harness)'}[r['method']],
                     seed=int(r['seed']), qid=r['qid'], f1=F, em=E, rl=L, sup=sup, calls=float(r['llm_calls'])))
d = pd.DataFrame(rows)
print('method | F1 | EM | ROUGE-L | supported | LLM calls')
for m in ['Vanilla RAG', 'EduRAG-Assist', 'Self-RAG*', 'CRAG*', 'FLARE*', 'Adaptive-RAG*', 'HiRAG*', 'Vanilla (baseline harness)']:
    x = d[d.method == m]; s = x.groupby('seed')[['f1', 'em', 'rl', 'sup']].mean()
    print(f'{m} | {s.f1.mean():.3f} ± {s.f1.std():.3f} | {s.em.mean():.3f} ± {s.em.std():.3f} | {s.rl.mean():.3f} | '
          f'{s.sup.mean():.3f} ± {s.sup.std():.3f} | {x.calls.mean():.1f}')
q = d.groupby(['method', 'qid'])[['f1', 'sup']].mean()
print('\nEduRAG-Assist minus each method (per-question means; Wilcoxon)')
for m in d.method.unique():
    if m == 'EduRAG-Assist': continue
    for k in ('f1', 'sup'):
        dd = (q.loc['EduRAG-Assist'][k] - q.loc[m][k]).dropna()
        print(f'  {m:28s} {k:3s} {dd.mean():+.3f}  p={wilcoxon(dd[dd != 0]).pvalue:.2g}  n={len(dd)}')
