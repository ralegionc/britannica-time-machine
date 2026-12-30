"""Does each answer actually follow from the passages it was given?

The anachronism detector in `s08` catches one kind of unfaithfulness, a word the
era never printed. It cannot catch the other kind: a sentence made entirely of
period words that the passages simply do not say. This stage checks for that,
claim by claim.

**Claims.** An answer is split into sentences, and each sentence with at least
three content words is one claim. Extractive answers are quotes, so each quoted
sentence is a claim with its citation stripped.

**The check** is natural language inference (NLI). A cross-encoder reads a
premise and a hypothesis and says whether the premise entails, contradicts or is
neutral on the hypothesis. The hypothesis is the claim. The premises are the
passages the answer was generated from, each on its own, and the claim counts as
supported if any one passage entails it with probability at least `THRESHOLD`.
An answer is supported if every one of its claims is.

**Why trust the checker.** Nothing here does, until it has been measured. The
`validate` phase scores the checker against claims labelled by hand
(`eval/faithfulness_labels.yaml`), where each label was decided by reading the
same passages the checker sees. Agreement and Cohen's kappa are reported for
every model tried, and only the model that agrees best is used for the
per-edition numbers.

Phases:

    sample    draw claims for hand labelling -> data/interim/faith_sample.txt
    validate  score each checker model against the hand labels
    score     check every answer file, write the per-edition and per-method tables
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import random
import re
import sys
from collections import defaultdict

import yaml

from common import ERAS, EVAL, INTERIM, PROC, TABLES, get_logger
from s08_answer import REFUSAL, content_words

log = get_logger("s08b")

LABELS = EVAL / "faithfulness_labels.yaml"
SAMPLE = INTERIM / "faith_sample.txt"
CACHE = INTERIM / "faith_cache.jsonl"
MODELS = ["cross-encoder/nli-deberta-v3-xsmall", "cross-encoder/nli-deberta-v3-base"]
THRESHOLD = 0.5
MIN_CONTENT_WORDS = 3

_CITE = re.compile(r"\s*\[[^\]]+\]")
_SENT = re.compile(r"(?<=[.;!?])\s+(?=[A-Z\"'(])")


# ---------------------------------------------------------------------- claims

def claims_of(answer: str) -> list[str]:
    """The checkable sentences of one answer, citations and quote marks removed."""
    if not answer or REFUSAL.lower() in answer.lower():
        return []
    text = _CITE.sub("", answer)
    # Extractive answers are a run of "quoted sentences"; split on the quotes
    # first so a semicolon inside a quote does not break it in two.
    parts = re.findall(r'"([^"]+)"', text) if text.lstrip().startswith('"') else [text]
    out = []
    for part in parts:
        for sent in _SENT.split(part.replace("\n", " ")):
            sent = sent.strip(' "\'')
            if len(content_words(sent)) >= MIN_CONTENT_WORDS:
                out.append(sent)
    return out


def answer_files() -> dict[str, str]:
    """{method label: path} for every answer file s08 has written."""
    out = {}
    for path in sorted(PROC.glob("answers*.jsonl")):
        suffix = path.stem[len("answers"):]
        label = {"": "extractive_bm25", "_local": "local_bm25"}.get(suffix, suffix.strip("_"))
        out[label] = path
    return out


def load_answers(path) -> list[dict]:
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    return [r for r in rows if r.get("passages") is not None]


# --------------------------------------------------------------------- checker

class NLIChecker:
    """A cross-encoder NLI model on the CPU, returning P(entailment)."""

    def __init__(self, model_id: str, threads: int | None = None):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        torch.set_num_threads(threads or min(8, os.cpu_count() or 4))
        self.torch = torch
        self.model_id = model_id
        self.tok = AutoTokenizer.from_pretrained(model_id)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_id)
        self.model.eval()
        labels = {v.lower(): int(k) for k, v in self.model.config.id2label.items()}
        self.entail = labels["entailment"]

    def entailment(self, pairs: list[tuple[str, str]], batch: int = 8) -> list[float]:
        out = []
        for i in range(0, len(pairs), batch):
            prem = [p for p, _h in pairs[i:i + batch]]
            hyp = [h for _p, h in pairs[i:i + batch]]
            enc = self.tok(prem, hyp, truncation="only_first", max_length=384,
                           padding=True, return_tensors="pt")
            with self.torch.no_grad():
                probs = self.model(**enc).logits.softmax(-1)[:, self.entail]
            out += [float(p) for p in probs]
        return out


class Cache:
    """Entailment scores keyed by (model, premise, claim), so reruns are free."""

    def __init__(self, path=CACHE):
        self.path = path
        self.data: dict[str, float] = {}
        if path.exists():
            for line in open(path, encoding="utf-8"):
                r = json.loads(line)
                self.data[r["k"]] = r["p"]
        self.fh = open(path, "a", encoding="utf-8")

    @staticmethod
    def key(model: str, premise: str, claim: str) -> str:
        import hashlib
        return hashlib.sha1(f"{model}\x00{premise}\x00{claim}".encode()).hexdigest()

    def get(self, k):
        return self.data.get(k)

    def put(self, k, p):
        self.data[k] = p
        self.fh.write(json.dumps({"k": k, "p": round(p, 5)}) + "\n")


def support(checker: NLIChecker, cache: Cache, claim: str,
            passages: list[str]) -> float:
    """Best entailment probability of a claim over the passages, one at a time."""
    keys = [Cache.key(checker.model_id, p, claim) for p in passages]
    todo = [(p, claim) for p, k in zip(passages, keys) if cache.get(k) is None]
    if todo:
        for (p, _c), prob in zip(todo, checker.entailment(todo)):
            cache.put(Cache.key(checker.model_id, p, claim), prob)
    return max((cache.get(k) for k in keys), default=0.0)


# ----------------------------------------------------------------------- phases

def sample(n: int, seed: int, methods: set[str] | None = None) -> None:
    """Claims for hand labelling, spread across methods and eras."""
    pool = []
    for label, path in answer_files().items():
        if methods and label not in methods:
            continue
        for r in load_answers(path):
            for c in claims_of(r["answer"]):
                pool.append((label, r, c))
    rng = random.Random(seed)
    rng.shuffle(pool)
    # Stratify: round-robin over (method, era group) so no one cell dominates.
    by_cell = defaultdict(list)
    for item in pool:
        group = "late" if item[1]["era"] in ("1911", "modern") else "early"
        by_cell[(item[0], group)].append(item)
    picked = []
    while len(picked) < n and any(by_cell.values()):
        for cell in sorted(by_cell):
            if by_cell[cell] and len(picked) < n:
                picked.append(by_cell[cell].pop())
    with open(SAMPLE, "w", encoding="utf-8") as fh:
        for i, (label, r, c) in enumerate(picked, 1):
            fh.write(f"=== {i}  method={label}  question={r['question']}  era={r['era']}\n")
            fh.write(f"CLAIM: {c}\n")
            for p in r["passages"]:
                fh.write(f"--- [{p['doc_id']}]\n{p['text']}\n")
            fh.write("\n")
    log.info("%d claims from %d candidates -> %s", len(picked), len(pool), SAMPLE)


def load_labels() -> list[dict]:
    doc = yaml.safe_load(LABELS.read_text(encoding="utf-8")) or {}
    return doc.get("claims", [])


def passages_for(label: str, question: str, era: str) -> list[str]:
    path = answer_files()[label]
    for r in load_answers(path):
        if r["question"] == question and r["era"] == era:
            return [p["text"] for p in r["passages"]]
    raise KeyError(f"{label} {question} {era}")


def agreement(gold: list[bool], pred: list[bool]) -> dict:
    n = len(gold)
    tp = sum(g and p for g, p in zip(gold, pred))
    tn = sum((not g) and (not p) for g, p in zip(gold, pred))
    fp = sum((not g) and p for g, p in zip(gold, pred))
    fn = sum(g and (not p) for g, p in zip(gold, pred))
    acc = (tp + tn) / n if n else 0.0
    pg, pp = sum(gold) / n, sum(pred) / n
    pe = pg * pp + (1 - pg) * (1 - pp)
    kappa = (acc - pe) / (1 - pe) if pe < 1 else 0.0
    return {"n": n, "agreement": round(acc, 3), "kappa": round(kappa, 3),
            "tp": tp, "tn": tn, "fp": fp, "fn": fn,
            "precision_supported": round(tp / (tp + fp), 3) if tp + fp else "",
            "recall_supported": round(tp / (tp + fn), 3) if tp + fn else ""}


def validate(models: list[str]) -> str:
    labels = load_labels()
    if not labels:
        raise SystemExit(f"no hand labels in {LABELS}")
    cache = Cache()
    rows, best = [], (None, -2.0)
    gold = [c["label"] == "supported" for c in labels]
    for model_id in models:
        checker = NLIChecker(model_id)
        probs = [support(checker, cache, c["claim"],
                         passages_for(c["method"], c["question"], c["era"]))
                 for c in labels]
        for thr in (0.3, 0.5, 0.7):
            stats = agreement(gold, [p >= thr for p in probs])
            rows.append({"model": model_id, "threshold": thr, **stats})
            log.info("%-38s thr %.1f  agreement %.2f  kappa %.2f  (fp %d, fn %d)",
                     model_id, thr, stats["agreement"], stats["kappa"],
                     stats["fp"], stats["fn"])
        main = next(r for r in rows if r["model"] == model_id and r["threshold"] == THRESHOLD)
        if main["kappa"] > best[1]:
            best = (model_id, main["kappa"])
        for c, p in zip(labels, probs):
            c.setdefault("scores", {})[model_id] = round(p, 3)
    out = TABLES / "faithfulness_validation.csv"
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    detail = TABLES / "faithfulness_validation_claims.csv"
    with detail.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["method", "question", "era", "label"] + models + ["claim"])
        for c in labels:
            w.writerow([c["method"], c["question"], c["era"], c["label"]] +
                       [c["scores"][m] for m in models] + [c["claim"]])
    log.info("validation -> %s; best checker at threshold %.1f: %s", out, THRESHOLD, best[0])
    return best[0]


def score_all(model_id: str) -> None:
    checker = NLIChecker(model_id)
    cache = Cache()
    per_answer = []
    for label, path in answer_files().items():
        rows = load_answers(path)
        if not rows:
            log.warning("%s has no stored passages: rerun s08", path.name)
            continue
        for r in rows:
            claims = claims_of(r["answer"])
            if not claims:
                continue
            texts = [p["text"] for p in r["passages"]]
            probs = [support(checker, cache, c, texts) for c in claims]
            ok = [p >= THRESHOLD for p in probs]
            per_answer.append({"method": label, "question": r["question"],
                               "kind": r.get("kind", ""), "topic": r.get("topic", ""),
                               "era": r["era"], "claims": len(claims),
                               "supported_claims": sum(ok),
                               "answer_supported": int(all(ok)),
                               "min_support": round(min(probs), 3)})
        log.info("%-20s %d answers checked", label, sum(1 for a in per_answer
                                                       if a["method"] == label))
    out = TABLES / "faithfulness_answers.csv"
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(per_answer[0].keys()))
        w.writeheader()
        w.writerows(per_answer)

    summary = []
    methods = sorted({a["method"] for a in per_answer})
    for method in methods:
        for era in ERAS + ["all"]:
            sel = [a for a in per_answer if a["method"] == method
                   and (era == "all" or a["era"] == era)]
            if not sel:
                continue
            n_claims = sum(a["claims"] for a in sel)
            summary.append({
                "method": method, "era": era, "answers": len(sel),
                "answers_supported": round(sum(a["answer_supported"] for a in sel) / len(sel), 3),
                "claims": n_claims,
                "claims_supported": round(sum(a["supported_claims"] for a in sel) / n_claims, 3),
            })
    out2 = TABLES / "faithfulness_by_era.csv"
    with out2.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)
    for s in summary:
        if s["era"] == "all":
            log.info("%-20s %4d answers, %.0f%% fully supported, %.0f%% of claims",
                     s["method"], s["answers"], 100 * s["answers_supported"],
                     100 * s["claims_supported"])
    log.info("faithfulness -> %s, %s (checker %s, threshold %.1f)", out, out2,
             model_id, THRESHOLD)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--phases", default="validate,score")
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--model", default="", help="score with this model, skip choosing")
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--sample-methods", default="",
                    help="comma separated answer runs to draw the sample from")
    args = ap.parse_args()
    phases = {p.strip() for p in args.phases.split(",") if p.strip()}
    if "sample" in phases:
        sample(args.n, args.seed,
               {m.strip() for m in args.sample_methods.split(",") if m.strip()} or None)
    chosen = args.model
    if "validate" in phases:
        chosen = validate([m.strip() for m in args.models.split(",") if m.strip()])
    if "score" in phases:
        score_all(chosen or MODELS[-1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
