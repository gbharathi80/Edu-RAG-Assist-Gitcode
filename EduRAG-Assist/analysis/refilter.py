"""Re-apply the corrected verification filter (the answer line is never removed) to stored runs.
Uses the verifier decisions stored with each record (pre_claims) and the project's own filter code."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from config import RAGConfig
from modules.hallucination_detector import HallucinationDetector
D = HallucinationDetector(RAGConfig())
VER = {'full', 'full_minus_mmr', 'full_minus_cit', 'plus_ver'}

def refilter(rec):
    """Return (delivered_answer, [(claim_text, supported, on_answer_line), ...])."""
    raw = rec['raw_answer']
    claims = D.extract_claims(raw, rec['question'])
    sup = {}
    for c in rec['pre_claims']:
        sup.setdefault(c['text'], c['supported'])
    t = raw.strip()
    if '\n' in t:
        first = t.split('\n', 1)[0]
    else:
        m = re.match(r'(.+?[.!?])(\s+)', t, re.S)
        first = m.group(1) if m else t
    for c in claims:
        c.is_supported = bool(sup.get(c.text, True))
    final = D.filter_hallucinated_claims(raw, claims)[0] if rec['config'] in VER else raw
    body = final.split('\n\n', 1)[1] if final.startswith('[Warning') else final
    kept = [(c.text, c.is_supported, c.source_sentence.strip() in first) for c in claims
            if c.source_sentence.strip()[:40].lower() in body.lower()]
    return final, kept
