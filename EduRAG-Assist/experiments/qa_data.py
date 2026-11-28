"""
Dataset loaders for the unified EduRAG-Assist protocol.

Every loader returns (items, corpus):
  items  : list of dicts {qid, question, choices (dict letter->text or None),
           gold (letter for MC, list of answer strings for span QA), gold_doc_ids}
  corpus : list of config.Document (the retrieval knowledge base)

Sampling is deterministic: items are shuffled with numpy RandomState(sample_seed)
and the first n are kept. Report n, split and sample_seed in every table caption.
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import Document  # noqa: E402

LETTERS = "abcdefgh"


def read_jsonl(path):
    """Yield records, skipping a truncated last line (e.g. after a time-limit kill)."""
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def _sample(items, n, sample_seed):
    idx = np.random.RandomState(sample_seed).permutation(len(items))
    keep = idx if (n is None or n <= 0) else idx[:n]
    return [items[i] for i in keep]


def _paragraphs(text, max_words=120):
    """Split long text into ~max_words passages on sentence boundaries."""
    sents = re.split(r"(?<=[.!?])\s+", text.strip())
    out, cur = [], []
    for s in sents:
        cur.append(s)
        if sum(len(x.split()) for x in cur) >= max_words:
            out.append(" ".join(cur)); cur = []
    if cur:
        out.append(" ".join(cur))
    return [p for p in out if p.strip()]


# ── TQA (textual, non-diagram questions) ─────────────────────────────────────
def load_tqa(path, n=500, sample_seed=2026):
    """
    path: tqa_v1_val.json or tqa_v1_test.json from the official TQA release
    (https://prior.allenai.org/projects/tqa). Uses only lesson TEXT (topics) and
    nonDiagramQuestions (multiple choice + true/false). Check the field names
    against your copy of the release; they follow the v1 JSON schema.
    """
    lessons = json.load(open(path, encoding="utf-8"))
    corpus, items, skipped = [], [], 0
    for les in lessons:
        lid = les.get("globalID") or les.get("lessonName")
        topic_ids = []
        for tid, topic in (les.get("topics") or {}).items():
            text = (topic.get("content") or {}).get("text", "").strip()
            if not text:
                continue
            did = f"{lid}::{tid}"
            corpus.append(Document(doc_id=did, content=text,
                                   metadata={"source": f"{les.get('lessonName')} / {topic.get('topicName', tid)}"}))
            topic_ids.append(did)
        for qid, q in ((les.get("questions") or {}).get("nonDiagramQuestions") or {}).items():
            choices = {}
            for key, ch in sorted((q.get("answerChoices") or {}).items()):
                txt = (ch.get("processedText") or ch.get("rawText") or "").strip()
                if txt:
                    choices[key.lower()] = txt
            ca = q.get("correctAnswer") or {}
            gold = (ca.get("processedText") or "").strip().lower().rstrip(".")
            question = ((q.get("beingAsked") or {}).get("processedText") or "").strip()
            if gold not in choices:  # correct answer given as option text, not letter
                raw = (ca.get("rawText") or "").strip().lower().rstrip(".")
                match = [k for k, v in choices.items() if v.lower().rstrip(".") in (gold, raw)]
                gold = match[0] if len(match) == 1 else gold
            if not question or not choices or gold not in choices:
                skipped += 1
                continue
            items.append({"qid": qid, "question": question, "choices": choices,
                          "gold": gold, "gold_doc_ids": topic_ids,
                          "subtype": q.get("questionSubType", "")})
    print(f"TQA: {len(items)} usable non-diagram questions, {skipped} skipped, {len(corpus)} topics")
    return _sample(items, n, sample_seed), corpus


# ── SciQ (science exam questions with a support paragraph) ───────────────────
def load_sciq(split="test", n=500, sample_seed=2026):
    from datasets import load_dataset
    ds = load_dataset("allenai/sciq", split=split)
    rng = np.random.RandomState(sample_seed)
    corpus, items = [], []
    for i, ex in enumerate(ds):
        if not ex["support"].strip():
            continue
        did = f"sciq_{split}_{i}"
        corpus.append(Document(doc_id=did, content=ex["support"].strip(), metadata={"source": did}))
        opts = [ex["correct_answer"], ex["distractor1"], ex["distractor2"], ex["distractor3"]]
        order = rng.permutation(4)
        choices = {LETTERS[j]: opts[k] for j, k in enumerate(order)}
        gold = LETTERS[int(np.where(order == 0)[0][0])]
        items.append({"qid": did, "question": ex["question"], "choices": choices,
                      "gold": gold, "gold_doc_ids": [did]})
    return _sample(items, n, sample_seed), corpus


# ── SQuAD 2.0 (answerable questions; corpus = all paragraphs of sampled articles)
def load_squad2(split="validation", n=500, sample_seed=2026):
    from datasets import load_dataset
    ds = load_dataset("rajpurkar/squad_v2", split=split)
    items_all = [ex for ex in ds if ex["answers"]["text"]]
    items_s = _sample(items_all, n, sample_seed)
    titles = {ex["title"] for ex in items_s}
    ctx_id, corpus = {}, []
    for ex in ds:
        if ex["title"] in titles and ex["context"] not in ctx_id:
            did = f"squad_{len(ctx_id)}"
            ctx_id[ex["context"]] = did
            corpus.append(Document(doc_id=did, content=ex["context"], metadata={"source": ex["title"]}))
    items = [{"qid": ex["id"], "question": ex["question"], "choices": None,
              "gold": list(dict.fromkeys(ex["answers"]["text"])),
              "gold_doc_ids": [ctx_id[ex["context"]]]} for ex in items_s]
    return items, corpus


# ── HotpotQA (distractor setting; corpus = the 10 paragraphs of every sampled question)
def load_hotpotqa(split="validation", n=500, sample_seed=2026):
    from datasets import load_dataset
    ds = load_dataset("hotpotqa/hotpot_qa", "distractor", split=split)
    items_s = _sample(list(ds), n, sample_seed)
    corpus, seen, items = [], {}, []
    for ex in items_s:
        gold_ids = []
        sup_titles = set(ex["supporting_facts"]["title"])
        for title, sents in zip(ex["context"]["title"], ex["context"]["sentences"]):
            text = "".join(sents).strip()
            if text not in seen:
                seen[text] = f"hp_{len(seen)}"
                corpus.append(Document(doc_id=seen[text], content=text, metadata={"source": title}))
            if title in sup_titles:
                gold_ids.append(seen[text])
        items.append({"qid": ex["id"], "question": ex["question"], "choices": None,
                      "gold": [ex["answer"]], "gold_doc_ids": gold_ids})
    return items, corpus


# ── TriviaQA (rc.wikipedia; entity pages split into ~120-word passages) ─────
def load_triviaqa(split="validation", n=500, sample_seed=2026):
    from datasets import load_dataset
    ds = load_dataset("mandarjoshi/trivia_qa", "rc.wikipedia", split=split)
    items_s = _sample(list(ds), n, sample_seed)
    corpus, items = [], []
    for ex in items_s:
        for page_i, ctx in enumerate(ex["entity_pages"]["wiki_context"]):
            for p_i, para in enumerate(_paragraphs(ctx)[:30]):
                corpus.append(Document(doc_id=f"tq_{ex['question_id']}_{page_i}_{p_i}", content=para,
                                       metadata={"source": ex["entity_pages"]["title"][page_i]}))
        aliases = list(dict.fromkeys([ex["answer"]["value"]] + ex["answer"]["aliases"]))
        items.append({"qid": ex["question_id"], "question": ex["question"], "choices": None,
                      "gold": aliases, "gold_doc_ids": []})  # no passage-level gold in TriviaQA
    return items, corpus


LOADERS = {"tqa": load_tqa, "sciq": load_sciq, "squad2": load_squad2,
           "hotpotqa": load_hotpotqa, "triviaqa": load_triviaqa}
