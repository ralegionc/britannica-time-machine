"""Tests for the stance reading behind the headline analysis in s09."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import s09_diff as s09  # noqa: E402

OLD, NEW = ["miasma", "bile"], ["bacillus", "vibrio"]


def rec(answer, passages=(), mode="extractive"):
    return {"mode": mode, "answer": answer,
            "passages": [{"doc_id": "x", "text": t} for t in passages]}


def test_a_new_term_anywhere_in_the_evidence_is_modern():
    assert s09.stance(rec("It spreads in water.", ["The comma bacillus of Koch."]),
                      OLD, NEW) == ("modern", "bacillus")


def test_old_terms_without_new_ones_are_outdated():
    assert s09.stance(rec('"A redundancy of bile."'), OLD, NEW) == ("outdated", "bile")


def test_new_beats_old_when_an_era_mentions_both():
    st, _ = s09.stance(rec("Once blamed on miasma, now on the vibrio."), OLD, NEW)
    assert st == "modern"


def test_abstention_is_never_wrong():
    assert s09.stance(rec("NO ANSWER IN THIS EDITION", ["bile"], "abstain_retrieval"),
                      OLD, NEW) == ("abstained", "")


def test_terms_match_whole_words_only():
    # "bilestone" is not "bile"
    assert s09.stance(rec("A bilestone was found."), OLD, NEW)[0] == "unclear"


def test_question_file_is_well_formed():
    doc = yaml.safe_load((ROOT / "eval" / "questions.yaml").read_text(encoding="utf-8"))
    qs = doc["questions"]
    assert 60 <= len(qs) <= 100
    assert len({q["id"] for q in qs}) == len(qs)
    topics = {"science", "medicine", "geography", "people", "politics", "technology"}
    kinds = {"replaced", "refined", "expanded", "absent", "stable"}
    for q in qs:
        assert q["topic"] in topics, q["id"]
        assert q["kind"] in kinds, q["id"]
        assert q["ask"].endswith("?"), q["id"]
        assert q.get("new_terms"), q["id"]
        for t in (q.get("old_terms") or []) + q["new_terms"]:
            assert t == t.lower() and " " not in t, (q["id"], t)
    assert {q["topic"] for q in qs} == topics
    assert sum(1 for q in qs if q.get("renamed_from")) >= 10


def test_every_gold_row_names_a_real_question():
    import csv
    path = ROOT / "eval" / "retrieval_gold.csv"
    if not path.exists():
        return
    ids = {q["id"] for q in yaml.safe_load(
        (ROOT / "eval" / "questions.yaml").read_text(encoding="utf-8"))["questions"]}
    with path.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert rows
    for r in rows:
        assert r["question"] in ids
        assert r["era"] in s09.ERAS
        assert r["doc_id"].startswith(r["era"] + ":")
