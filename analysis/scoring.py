"""Answer scoring for the general-QA datasets: SQuAD-normalised token F1, EM and ROUGE-L on the direct answer line."""
import os, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.metrics import clean_answer, squad_normalize
def toks(s): return squad_normalize(s).split()
def f1(p, g):
    pt, gt = toks(p), toks(g); c = sum((Counter(pt) & Counter(gt)).values())
    if c == 0: return 0.0
    pr, rc = c / len(pt), c / len(gt); return 2 * pr * rc / (pr + rc)
def _lcs(a, b):
    d = [0] * (len(b) + 1)
    for x in a:
        prev = 0
        for j, y in enumerate(b):
            cur = d[j + 1]; d[j + 1] = prev + 1 if x == y else max(d[j + 1], d[j]); prev = cur
    return d[-1]
def rouge_l(p, g):
    pt, gt = toks(p), toks(g); l = _lcs(pt, gt) if pt and gt else 0
    if l == 0: return 0.0
    pr, rc = l / len(pt), l / len(gt); return 2 * pr * rc / (pr + rc)
def answer_line(a):
    """The direct answer: the line labelled 'Line 1:' if the model wrote one, else the first non-empty line
    (citation markers and the low-confidence warning removed)."""
    lines = [l.strip() for l in clean_answer(a).strip().splitlines() if l.strip()]
    if not lines: return ''
    lab = [l for l in lines if re.match(r'^line\s*1\s*:', l, re.I)]
    return re.sub(r'^line\s*1\s*:\s*', '', lab[0] if lab else lines[0], flags=re.I)
def score(answer, golds):
    p = answer_line(answer)
    return (max(f1(p, g) for g in golds), float(max(squad_normalize(p) == squad_normalize(g) for g in golds)),
            max(rouge_l(p, g) for g in golds))
