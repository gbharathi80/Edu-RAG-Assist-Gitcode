"""
═══════════════════════════════════════════════════════════════════════════════
 Module 4: Hallucination Detection
═══════════════════════════════════════════════════════════════════════════════
 Mathematical Formulation:
   Given answer A, extract claims C = {c₁, c₂, ..., cₘ}
   For each claim cᵢ and evidence set E = {e₁, e₂, ..., eₖ}:

     support(cᵢ) = max_{eⱼ ∈ E} P(entailment | eⱼ, cᵢ)

   A claim is supported if support(cᵢ) ≥ τ (threshold).

   Hallucination Rate = |{cᵢ : support(cᵢ) < τ}| / |C|
   Faithfulness Score = (1/|C|) Σᵢ support(cᵢ)

 NLI Model: Cross-encoder that classifies (premise, hypothesis) into
            {entailment, neutral, contradiction}

 Complexity: O(m × k) NLI inferences per query
═══════════════════════════════════════════════════════════════════════════════
"""

import numpy as np
import re
import time
import logging
from typing import List, Dict, Tuple, Optional
from dataclasses import field

from config import RAGConfig, RetrievedDocument, Claim
from interfaces import BaseHallucinationDetector

logger = logging.getLogger(__name__)


class HallucinationDetector(BaseHallucinationDetector):
    """
    NLI-based hallucination detection with claim-level granularity.
    Uses a cross-encoder NLI model to check entailment between
    evidence passages and generated claims.
    """

    def __init__(self, config: RAGConfig):
        self.config = config
        self.nli_model = None
        self._last_metrics: Dict[str, float] = {}
        self._claim_counter = 0

    def _load_nli_model(self):
        """Lazy-load NLI cross-encoder model."""
        if self.nli_model is None:
            try:
                from sentence_transformers import CrossEncoder
                self.nli_model = CrossEncoder(
                    self.config.nli_model_name,
                    max_length=512
                )
                logger.info(f"Loaded NLI model: {self.config.nli_model_name}")
            except ImportError:
                logger.warning(
                    "sentence-transformers not installed. "
                    "Falling back to embedding-based similarity."
                )
            except Exception as e:
                logger.warning(f"Failed to load NLI model: {e}. Using fallback.")

    def extract_claims(self, text: str, question: Optional[str] = None) -> List[Claim]:
        """
        FIX (C5): wraps the sentence-level extractor. If no sentence survives the
        >=4-word filter (typical for concise extractive answers such as
        "10th century") and config.short_answer_policy == "qa_claim", the whole
        answer is verified as ONE claim formed as "<question> <answer>", so that
        concise answers are scored instead of silently producing 0 claims.
        """
        claims = []
        for c in self._extract_sentence_claims(text):
            # a sentence with an embedded quotation becomes separate claims for the
            # paraphrase and for the quoted text; all keep the original sentence,
            # so filtering removes the sentence if any of its parts is unsupported
            segs = [x for x in re.split(r'["\u201c\u201d]', c.text) if x.strip()]
            for k, seg in enumerate(segs):
                t = self._clean_claim(seg)
                if len(t.split()) >= 4:
                    self._claim_counter += 1
                    claims.append(Claim(claim_id=f"claim_{self._claim_counter:04d}",
                                        text=t, source_sentence=c.source_sentence))
        policy = getattr(self.config, "short_answer_policy", "qa_claim")
        if not claims and text.strip() and policy == "qa_claim":
            self._claim_counter += 1
            hyp = self._qa_hypothesis(question or "", text)
            claims = [Claim(
                claim_id=f"claim_{self._claim_counter:04d}",
                text=hyp,
                source_sentence=text.strip(),
            )]
        return claims


    # ── claim normalisation (round-2) ───────────────────────────────────────
    _SRC = r"(?:the\s+)?(?:context|passage|text|source\s*\d+)"
    _META = [
        r"^\(?[A-Ha-h]\)\s*(?:true|false)?\s*",                          # leading "(A) true"
        r"^(?:the\s+)?(?:correct\s+)?(?:answer|option)\s+is\s+\(?[A-Ha-h]\)?\s*[,.:]?\s*",
        r"^according\s+to\s+" + _SRC + r"\s*,?\s*",
        r",?\s*(?:as|where|which)\s+(?:it\s+)?(?:is\s+)?(?:stated|mentioned|described|explained|discussed|noted|shown)"
        r"(?:\s+(?:in|by)\s+" + _SRC + r")?(?:\s+as)?(?:\s+that)?\s*:?",
        r"\s*(?:in|from|by)\s+" + _SRC + r"\b",
        r"\[?\(?\bsource\s*\d+\)?\]?\s*:?",
        r"\[\d+\]",
    ]

    def _clean_claim(self, text: str) -> str:
        """Strip meta-language (option letters, 'according to the context',
        'as stated in Source 2', quote marks) that NLI cannot verify, keeping the
        factual content. The original sentence is kept in source_sentence."""
        t = text.strip()
        for pat in self._META:
            t = re.sub(pat, " ", t, flags=re.IGNORECASE)
        t = t.replace('"', "").replace("\u201c", "").replace("\u201d", "")
        t = re.sub(r"\s+([,.;:])", r"\1", re.sub(r"\s+", " ", t)).strip(" ,;:")
        t = re.sub(r"[,;:]\s*\.$", ".", t)
        if t and t[0].islower():
            t = t[0].upper() + t[1:]
        return t

    def _qa_hypothesis(self, question: str, answer: str) -> str:
        """Short answers: turn (question, answer) into one declarative claim.
        Multiple choice: '<stem>: <chosen option text>'. True/false: the
        statement itself, or 'It is not true that <statement>'."""
        q = question.strip()
        opts = dict(re.findall(r"\(([A-H])\)\s*(.+)", q))
        stem = re.sub(r"^Question:\s*", "", q.split("\nOptions:")[0]).strip()
        ans = answer.strip()
        m = re.match(r"^\W*\(?([A-Ha-h])\)?(\W|$)", ans)
        chosen = opts.get(m.group(1).upper()) if m else None
        if chosen is None:
            low = ans.lower()
            hits = [v for v in opts.values() if v.lower() in low]
            chosen = hits[0] if len(hits) == 1 else None
        if opts and chosen is not None:
            c = chosen.strip().lower()
            if c in ("true", "false") and set(v.strip().lower() for v in opts.values()) <= {"true", "false"}:
                st = stem.rstrip(".")
                return f"{st}." if c == "true" else f"It is not true that {st[0].lower() + st[1:]}."
            st = stem.rstrip(". ")
            joiner = " " if re.search(r"\b(by|of|to|is|are|was|were|the|a|an|called|as|in|from|with|for|on|into|than|and|or|be)$", st, re.I) else ": "
            return f"{st.rstrip(':?')}{joiner}{chosen.strip()}."
        return f"{stem} {self._clean_claim(ans)}".strip()

    def _extract_sentence_claims(self, text: str) -> List[Claim]:
        """
        Extract atomic claims from generated text.

        Strategy:
          - Split by sentences
          - Filter out short/non-factual sentences (questions, hedges)
          - Each remaining sentence = one claim

        For more advanced extraction, could use:
          - Constituency parsing for clause-level extraction
          - LLM-based decomposition

        Args:
            text: Generated answer text

        Returns:
            List of Claim objects
        """
        if not text.strip():
            return []

        # ── Sentence splitting ──
        # Handle common abbreviations to avoid false splits
        text_clean = text.replace("e.g.", "eg").replace("i.e.", "ie")
        text_clean = text_clean.replace("Dr.", "Dr").replace("Mr.", "Mr")
        text_clean = text_clean.replace("Mrs.", "Mrs").replace("Ms.", "Ms")
        text_clean = text_clean.replace("etc.", "etc")

        # Split on sentence boundaries
        # split on sentence ends AND line breaks (keeps an MC option line apart)
        sentences = re.split(r'(?<=[.!?])\s+|(?<=[.!?]["\u201d])\s+|\n+', text_clean.strip())

        claims = []
        for sent in sentences:
            sent = sent.strip()
            if not sent:
                continue

            # ── Filter non-factual sentences ──
            # Skip very short fragments
            if len(sent.split()) < 4:
                continue

            # Skip questions
            if sent.endswith("?"):
                continue

            # Skip hedging / meta-commentary
            hedge_patterns = [
                r"^(I think|I believe|Perhaps|Maybe|It seems|In my opinion)",
                r"^(Note:|Disclaimer:|Warning:)",
                r"^(However|But|Although),?\s*(it is|this is)\s*(important|worth)",
            ]
            is_hedge = any(re.match(p, sent, re.IGNORECASE) for p in hedge_patterns)
            if is_hedge:
                continue

            self._claim_counter += 1
            claims.append(Claim(
                claim_id=f"claim_{self._claim_counter:04d}",
                text=sent,
                source_sentence=sent,
            ))

        logger.info(f"Extracted {len(claims)} claims from {len(sentences)} sentences")
        return claims

    def verify_claims(
        self,
        claims: List[Claim],
        evidence: List[RetrievedDocument]
    ) -> List[Claim]:
        """
        Verify each claim against retrieved evidence using NLI.

        For each claim:
          1. Pair with every evidence passage
          2. Run NLI inference → P(entailment), P(neutral), P(contradiction)
          3. Take max entailment score across all evidence
          4. Flag as supported/unsupported based on threshold

        Args:
            claims: List of extracted claims
            evidence: List of retrieved documents (evidence passages)

        Returns:
            Same claims list with verification fields populated
        """
        if not claims or not evidence:
            # FIX (C5): never leave the previous question's metrics in place.
            # Zero verifiable claims is recorded explicitly; rates are None so they
            # are excluded from means instead of being averaged in as 0.
            self._last_metrics = {
                "hallucination_rate": None,
                "faithfulness_score": None,
                "num_claims": len(claims),
                "num_supported": 0,
                "num_unsupported": 0,
                "no_verifiable_claims": 1,
                "threshold_used": self.config.hallucination_threshold,
            }
            return claims

        t_start = time.time()
        evidence_texts = [doc.document.content for doc in evidence]
        evidence_ids = [doc.document.doc_id for doc in evidence]

        self._load_nli_model()

        if self.nli_model is not None:
            claims = self._verify_with_nli(claims, evidence_texts, evidence_ids)
        elif getattr(self.config, "allow_similarity_fallback", False):
            claims = self._verify_with_similarity(claims, evidence_texts, evidence_ids)
        else:
            # FIX: a silent fallback to cosine similarity would change the metric
            # without notice; fail loudly instead.
            raise RuntimeError(f"NLI model {self.config.nli_model_name} could not be loaded")

        # ── Compute aggregate metrics ──
        verify_time = time.time() - t_start
        supported_claims = [c for c in claims if c.is_supported]
        support_scores = [c.support_score for c in claims if c.support_score is not None]

        total = len(claims) if claims else 1
        self._last_metrics = {
            "no_verifiable_claims": 0,
            "hallucination_rate": 1.0 - (len(supported_claims) / total),
            "faithfulness_score": float(np.mean(support_scores)) if support_scores else 0.0,
            "num_claims": len(claims),
            "num_supported": len(supported_claims),
            "num_unsupported": total - len(supported_claims),
            "pct_unsupported_claims": ((total - len(supported_claims)) / total) * 100,
            "avg_support_score": float(np.mean(support_scores)) if support_scores else 0.0,
            "min_support_score": float(np.min(support_scores)) if support_scores else 0.0,
            "max_support_score": float(np.max(support_scores)) if support_scores else 0.0,
            "verification_time_ms": verify_time * 1000,
            "threshold_used": self.config.hallucination_threshold,
        }

        logger.info(
            f"Verified {len(claims)} claims in {verify_time*1000:.1f}ms | "
            f"Supported: {len(supported_claims)}/{len(claims)} | "
            f"Hallucination Rate: {self._last_metrics['hallucination_rate']:.2%}"
        )

        return claims

    @staticmethod
    def evidence_windows(text: str, size: int = 3, stride: int = 1) -> List[str]:
        """FIX (C14): split a passage into windows of up to `size` consecutive
        sentences. NLI cross-encoders read at most 512 tokens and are trained on
        short premises, so scoring a claim against a whole long passage truncates
        the evidence; support is the max over windows instead."""
        sents = [x.strip() for x in re.split(r'(?<=[.!?])\s+|\n+', text.strip()) if x.strip()]
        if len(sents) <= size:
            return [" ".join(sents)] if sents else [text]
        return [" ".join(sents[i:i + size]) for i in range(0, len(sents) - size + 1, stride)]

    def _verify_with_nli(
        self,
        claims: List[Claim],
        evidence_texts: List[str],
        evidence_ids: List[str]
    ) -> List[Claim]:
        """Verify claims using NLI cross-encoder model (sentence windows)."""
        size = getattr(self.config, "nli_window_sentences", 3)
        windows, owner = [], []
        for j, ev in enumerate(evidence_texts):
            for w in self.evidence_windows(ev, size=size):
                windows.append(w)
                owner.append(j)
        owner = np.array(owner)
        for claim in claims:
            scores = self.nli_model.predict([(w, claim.text) for w in windows], batch_size=64)
            ent = self._extract_entailment_scores(scores) if np.ndim(scores) == 2 else np.array(scores).flatten()
            best_w = int(np.argmax(ent))
            j = int(owner[best_w])
            claim.support_score = float(ent[best_w])
            claim.is_supported = claim.support_score >= self.config.hallucination_threshold
            claim.supporting_doc_ids = [evidence_ids[j]]
            claim.evidence_text = windows[best_w][:300]
        return claims

    def _verify_with_nli_whole_passage(
        self,
        claims: List[Claim],
        evidence_texts: List[str],
        evidence_ids: List[str]
    ) -> List[Claim]:
        """Previous behaviour (whole passage as premise), kept for reference."""
        for claim in claims:
            best_score = 0.0
            best_evidence_id = None
            best_evidence_text = None

            # Create all (evidence, claim) pairs for this claim
            pairs = [(ev, claim.text) for ev in evidence_texts]

            if pairs:
                # NLI prediction: returns scores for [contradiction, neutral, entailment]
                scores = self.nli_model.predict(pairs)

                # Handle different output formats
                if isinstance(scores, np.ndarray) and scores.ndim == 2:
                    # Multi-class output: take entailment score (index 2 typically)
                    # For deberta-nli: labels are [contradiction, entailment, neutral]
                    # or [entailment, neutral, contradiction] depending on model
                    entailment_scores = self._extract_entailment_scores(scores)
                else:
                    # Single score output (some models)
                    entailment_scores = np.array(scores).flatten()

                best_idx = int(np.argmax(entailment_scores))
                best_score = float(entailment_scores[best_idx])
                best_evidence_id = evidence_ids[best_idx]
                best_evidence_text = evidence_texts[best_idx]

            claim.support_score = best_score
            claim.is_supported = best_score >= self.config.hallucination_threshold
            if best_evidence_id:
                claim.supporting_doc_ids = [best_evidence_id]
            if best_evidence_text:
                claim.evidence_text = best_evidence_text[:200]

        return claims

    def _extract_entailment_scores(self, scores: np.ndarray) -> np.ndarray:
        """
        Extract entailment probabilities from NLI output.
        Handles different label orderings across models.
        """
        # Apply softmax if raw logits
        from scipy.special import softmax as sp_softmax
        probs = sp_softmax(scores, axis=1)
        return probs[:, self._entailment_index(probs.shape[1])]

    def _entailment_index(self, n_labels: int) -> int:
        """
        FIX (C1): read the entailment column from the model's own id2label.
        cross-encoder/nli-deberta-v3-small uses
        {0: contradiction, 1: entailment, 2: neutral}; the previous code took
        the LAST column, i.e. P(neutral), as the entailment probability.
        """
        if getattr(self, "_ent_idx", None) is not None:
            return self._ent_idx
        idx = None
        try:
            id2label = self.nli_model.config.id2label  # CrossEncoder exposes .config
            for k, v in id2label.items():
                if str(v).lower().startswith("entail"):
                    idx = int(k)
        except Exception:
            pass
        if idx is None:
            if n_labels == 2:
                idx = 1
            else:
                raise ValueError(
                    "Cannot find an 'entailment' label in the NLI model's id2label; "
                    "set it explicitly instead of guessing."
                )
        self._ent_idx = idx
        logger.info(f"NLI entailment column = {idx}")
        return idx

    def _verify_with_similarity(
        self,
        claims: List[Claim],
        evidence_texts: List[str],
        evidence_ids: List[str]
    ) -> List[Claim]:
        """
        Fallback: verify claims using embedding cosine similarity.
        Less accurate than NLI but requires no additional model.
        """
        try:
            from sentence_transformers import SentenceTransformer
            model = SentenceTransformer("all-MiniLM-L6-v2")

            claim_texts = [c.text for c in claims]
            claim_embs = model.encode(claim_texts, normalize_embeddings=True)
            evidence_embs = model.encode(evidence_texts, normalize_embeddings=True)

            # Cosine similarity matrix: (n_claims, n_evidence)
            sim_matrix = claim_embs @ evidence_embs.T

            for i, claim in enumerate(claims):
                best_idx = int(np.argmax(sim_matrix[i]))
                best_score = float(sim_matrix[i, best_idx])

                # Map similarity to support score (calibrate threshold accordingly)
                claim.support_score = best_score
                claim.is_supported = best_score >= self.config.hallucination_threshold
                claim.supporting_doc_ids = [evidence_ids[best_idx]]
                claim.evidence_text = evidence_texts[best_idx][:200]

        except ImportError:
            logger.error("No model available for hallucination detection.")
            # Mark all claims as unverified
            for claim in claims:
                claim.support_score = 0.0
                claim.is_supported = None

        return claims

    def filter_hallucinated_claims(
        self,
        answer: str,
        claims: List[Claim]
    ) -> Tuple[str, List[Claim]]:
        """
        Remove or flag hallucinated content from the answer.

        Strategy: Remove sentences that map to unsupported claims.
        Returns the filtered answer and the list of removed claims.

        Args:
            answer: Original generated answer
            claims: Verified claims

        Returns:
            (filtered_answer, removed_claims)
        """
        unsupported = [c for c in claims if c.is_supported is False]
        if not unsupported:
            return answer, []

        # FIX (C15): the direct answer (line 1) is never removed. Removing it can
        # delete a correct answer; it is verified and reported, and only the
        # explanation sentences that follow it are filtered.
        head, rest = "", answer.strip()
        if getattr(self.config, "protect_answer_line", True):
            if "\n" in rest:
                head, rest = rest.split("\n", 1)
                head = head.rstrip() + "\n"
                rest = rest.lstrip("\n")
            else:   # single-line answer: protect its first sentence
                m = re.match(r'(.+?[.!?])(\s+)(.*)$', rest, re.S)
                if m:
                    head, rest = m.group(1) + " ", m.group(3)
        # Remove unsupported sentences, keeping the original separators
        parts = re.split(r'((?<=[.!?])\s+|(?<=[.!?]["\u201d])\s+|\n+)', rest.strip())
        sentences = parts[0::2]
        seps = parts[1::2] + [""]

        unsupported_texts = {c.source_sentence.lower().strip() for c in unsupported}

        kept = []
        filtered_sentences = []
        for sent, sep in zip(sentences, seps):
            sent_clean = sent.strip().lower()
            is_unsupported = any(
                self._fuzzy_match(sent_clean, ut) for ut in unsupported_texts
            )
            if not is_unsupported:
                filtered_sentences.append(sent)
                kept.append(sent + sep)

        filtered_answer = (head + "".join(kept)).strip()

        # If no claim is supported (or everything was removed), keep the
        # original answer with a low-confidence warning
        warning = ("[Warning: Low confidence in generated answer. "
                   "Please verify with original sources.]\n\n")
        if not filtered_answer.strip():
            filtered_answer = warning + answer
        elif all(c.is_supported is False for c in claims):
            # nothing verified: deliver the answer line only, flagged
            filtered_answer = warning + filtered_answer

        logger.info(
            f"Filtered {len(unsupported)} unsupported claims. "
            f"Original: {len(sentences)} sentences → Filtered: {len(filtered_sentences)}"
        )

        return filtered_answer, unsupported

    def _fuzzy_match(self, text1: str, text2: str, threshold: float = 0.8) -> bool:
        """Simple fuzzy matching based on word overlap."""
        words1 = set(text1.split())
        words2 = set(text2.split())
        if not words1 or not words2:
            return False
        overlap = len(words1 & words2)
        return overlap / max(len(words1), len(words2)) >= threshold

    def get_metrics(self) -> Dict[str, float]:
        """Return hallucination detection metrics from last verification."""
        return self._last_metrics.copy()

    def get_detailed_report(self, claims: List[Claim]) -> Dict:
        """
        Generate a detailed hallucination report for the UI.

        Returns:
            Dict with structured report data for visualization
        """
        supported = [c for c in claims if c.is_supported is True]
        unsupported = [c for c in claims if c.is_supported is False]
        unverified = [c for c in claims if c.is_supported is None]

        return {
            "summary": {
                "total_claims": len(claims),
                "supported": len(supported),
                "unsupported": len(unsupported),
                "unverified": len(unverified),
                "hallucination_rate": len(unsupported) / max(len(claims), 1),
                "faithfulness_score": np.mean(
                    [c.support_score for c in claims if c.support_score is not None]
                ) if claims else 0.0,
            },
            "claims_detail": [
                {
                    "id": c.claim_id,
                    "text": c.text,
                    "is_supported": c.is_supported,
                    "support_score": c.support_score,
                    "evidence": c.evidence_text,
                    "supporting_docs": c.supporting_doc_ids,
                }
                for c in claims
            ],
        }