"""Word search against meaning search against both, on a hand-checked set.

Two measurements, because each covers the other's blind spot.

**The hand-checked set** (`eval/retrieval_gold.csv`) is real questions from
`eval/questions.yaml` paired with the entry in each era that should answer them.
Every row was proposed by a headword match (including the subject's old names)
and then read and kept or thrown out by hand; the `note` column says why when
the call was not obvious. A question can have more than one correct entry in an
era, because the volumes repeat entries and the supplements restate them.

Each question is asked two ways:

`question`  the question exactly as a reader would type it. This is the honest
            test, and the one where renamed subjects should hurt word search:
            "What causes tuberculosis?" shares no word with CONSUMPTION.
`named`     the question plus the subject's headwords, old names included, which
            is how `s08` searches. This measures the alias list as much as the
            search method.

**The automatic set** is `s07`'s: the opening words of a modern article with the
subject's own name removed, gold answers from the linker. It is larger and
nobody chose it, but its answers are only as good as the linker.

Scores are entry-level: a hit is any chunk of a correct entry in the top k.

    python src/s07c_retrieval_check.py
    python src/s07c_retrieval_check.py --methods bm25,dense,hybrid --skip-auto
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
import statistics
import sys
from collections import defaultdict

import yaml

from common import ERAS, EVAL, INTERIM, TABLES, get_logger
from retrieval import Searcher
from s08_answer import content_words, question_query

log = get_logger("s07c")

CHUNKS_DB = INTERIM / "chunks.sqlite"
GOLD = EVAL / "retrieval_gold.csv"
QUERIES = INTERIM / "queries.jsonl"
K = 10
CELLS = INTERIM / "retrieval_check_cells.jsonl"   # resumable: one line per search
_WORD = re.compile(r"[A-Za-z][A-Za-z'\-]+")


def load_gold(path=GOLD) -> dict[tuple[str, str], set[str]]:
    gold: dict[tuple[str, str], set[str]] = defaultdict(set)
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            gold[(row["question"], row["era"])].add(row["doc_id"])
    return gold


def score(ranked: list[str], gold: set[str]) -> dict:
    pos = next((i for i, d in enumerate(ranked, 1) if d in gold), 0)
    return {"r1": int(pos == 1), "r5": int(0 < pos <= 5), "r10": int(0 < pos <= 10),
            "rr": 1.0 / pos if pos else 0.0}


def summarise(cells: list[dict]) -> dict:
    n = len(cells)
    if not n:
        return {"n": 0, "recall_at_1": "", "recall_at_5": "", "recall_at_10": "", "mrr": ""}
    return {"n": n,
            "recall_at_1": round(sum(c["r1"] for c in cells) / n, 3),
            "recall_at_5": round(sum(c["r5"] for c in cells) / n, 3),
            "recall_at_10": round(sum(c["r10"] for c in cells) / n, 3),
            "mrr": round(statistics.fmean(c["rr"] for c in cells), 3)}


def era_group(era: str) -> str:
    if era in ("1911", "modern"):
        return era
    return "1771-1817" if int(era) <= 1817 else "1823-1860"


class Done:
    """Searches already scored, so a stopped run resumes where it left off."""

    def __init__(self, path=CELLS):
        self.rows = {}
        if path.exists():
            for line in open(path, encoding="utf-8"):
                r = json.loads(line)
                self.rows[r["key"]] = r
        self.fh = open(path, "a", encoding="utf-8")

    def get(self, key):
        return self.rows.get(key)

    def put(self, key, row):
        row = {"key": key, **row}
        self.rows[key] = row
        self.fh.write(json.dumps(row) + "\n")
        self.fh.flush()
        return row


def hand_checked(searcher: Searcher, methods: list[str], done: "Done") -> list[dict]:
    questions = {q["id"]: q for q in
                 yaml.safe_load((EVAL / "questions.yaml").read_text(encoding="utf-8"))["questions"]}
    gold = load_gold()
    cells = []
    # Era by era, so each era's dense matrix is loaded once.
    rank = {e: i for i, e in enumerate(ERAS)}
    for (qid, era), docs in sorted(gold.items(), key=lambda kv: (rank[kv[0][1]], kv[0][0])):
        q = questions[qid]
        q_terms, terms, named_text = question_query(q)
        renamed = bool(q.get("renamed_from"))
        for mode, text, words in (("question", q["ask"], q_terms),
                                  ("named", named_text, terms)):
            for method in methods:
                key = f"hand|{qid}|{era}|{mode}|{method}"
                row = done.get(key)
                if row is None:
                    ranked = [d for d, _c, _s in searcher.search(era, method, text, words, K)]
                    row = done.put(key, {"question": qid, "era": era, "mode": mode,
                                         "method": method, "renamed": renamed,
                                         "topic": q.get("topic", ""),
                                         "top": ranked[:3], **score(ranked, docs)})
                cells.append({k: v for k, v in row.items() if k != "key"})
        log.info("%-22s %-7s done", qid, era)
    return cells


def automatic(searcher: Searcher, methods: list[str], limit: int, done: "Done") -> list[dict]:
    if not QUERIES.exists():
        log.warning("no %s: run s07 --phases queries", QUERIES)
        return []
    queries = [json.loads(l) for l in QUERIES.open(encoding="utf-8")][:limit]
    prepared = []
    for q in queries:
        # The word query is s07's, which already has the subject's name removed.
        words = [w.strip('"') for w in q["query"].split(" OR ")]
        kept = set(words)
        content = set(content_words(q["source"]))
        # The dense query is the same opening with the same words removed: keep a
        # word if it is a function word or one of the terms s07 kept.
        text = " ".join(m.group(0) for m in _WORD.finditer(q["source"])
                        if m.group(0).lower() in kept or m.group(0).lower() not in content)
        prepared.append((words, text, q["gold"]))
    cells = []
    for era in ERAS:
        if era == "modern":  # the query is the modern article itself
            continue
        for i, (words, text, gold) in enumerate(prepared):
            docs = gold.get(era)
            if not docs:
                continue
            for method in methods:
                key = f"auto|{i}|{era}|{method}"
                row = done.get(key)
                if row is None:
                    ranked = [d for d, _c, _s in searcher.search(era, method, text, words, K)]
                    row = done.put(key, {"query": i, "era": era, "method": method,
                                         **score(ranked, set(docs))})
                cells.append({k: v for k, v in row.items() if k != "key"})
        log.info("automatic set: %s done", era)
    return cells


def write(rows: list[dict], name: str) -> None:
    out = TABLES / name
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    log.info("-> %s", out)


def tables(cells: list[dict], auto: list[dict], methods: list[str]) -> None:
    rows = []
    for mode in ("question", "named"):
        for method in methods:
            sel = [c for c in cells if c["mode"] == mode and c["method"] == method]
            for label, test in [("all", lambda c: True),
                                ("renamed subjects", lambda c: c["renamed"]),
                                ("other subjects", lambda c: not c["renamed"])] + \
                               [(g, (lambda g: lambda c: era_group(c["era"]) == g)(g))
                                for g in ("1771-1817", "1823-1860", "1911", "modern")]:
                rows.append({"set": "hand-checked", "mode": mode, "method": method,
                             "slice": label, **summarise([c for c in sel if test(c)])})
    for method in methods:
        sel = [c for c in auto if c["method"] == method]
        for label, test in [("all", lambda c: True)] + \
                           [(g, (lambda g: lambda c: era_group(c["era"]) == g)(g))
                            for g in ("1771-1817", "1823-1860", "1911")]:
            rows.append({"set": "automatic", "mode": "description", "method": method,
                         "slice": label, **summarise([c for c in sel if test(c)])})
    rows = [r for r in rows if r["n"]]
    write(rows, "retrieval_check.csv")

    per_era = []
    for mode in ("question", "named"):
        for method in methods:
            for era in ERAS:
                sel = [c for c in cells if c["mode"] == mode and c["method"] == method
                       and c["era"] == era]
                if sel:
                    per_era.append({"mode": mode, "method": method, "era": era,
                                    **summarise(sel)})
    write(per_era, "retrieval_check_by_era.csv")
    write([{k: (" | ".join(v) if isinstance(v, list) else v) for k, v in c.items()}
           for c in cells], "retrieval_check_cells.csv")

    for r in rows:
        if r["slice"] in ("all", "renamed subjects"):
            log.info("%-12s %-11s %-7s %-17s n=%-4d r@1 %.2f r@10 %.2f mrr %.2f",
                     r["set"], r["mode"], r["method"], r["slice"], r["n"],
                     r["recall_at_1"], r["recall_at_10"], r["mrr"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--methods", default="bm25,dense,hybrid,rerank")
    ap.add_argument("--auto-methods", default="bm25,dense,hybrid",
                    help="the reranker is too slow for the automatic set on a CPU")
    ap.add_argument("--auto-limit", type=int, default=300)
    ap.add_argument("--skip-auto", action="store_true")
    args = ap.parse_args()
    methods = [m.strip() for m in args.methods.split(",") if m.strip()]
    con = sqlite3.connect(CHUNKS_DB, timeout=120)
    searcher = Searcher(con)
    done = Done()
    cells = hand_checked(searcher, methods, done)
    tables(cells, [], methods)      # write the hand-checked tables before the slow part
    auto = [] if args.skip_auto else automatic(
        searcher, [m.strip() for m in args.auto_methods.split(",")], args.auto_limit, done)
    tables(cells, auto, methods)
    return 0


if __name__ == "__main__":
    sys.exit(main())
