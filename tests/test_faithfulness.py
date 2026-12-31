"""Tests for claim splitting and the agreement statistics in s08b."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import s08b_faithfulness as s08b  # noqa: E402


def test_extractive_answers_split_on_quotes_and_lose_citations():
    answer = ('"CHOLERA morbus, a violent purging and vomiting of bile; it is cured '
              'by opiates." [1771:v:9] "The cure is attempted by warm fomentations '
              'and opiates." [1771:v:12]')
    claims = s08b.claims_of(answer)
    assert len(claims) == 2
    assert all("[" not in c and '"' not in c for c in claims)
    assert claims[0].startswith("CHOLERA morbus")


def test_free_text_answers_split_into_sentences():
    answer = ("Cholera is caused by bile. It is treated with opiates and warm "
              "baths. Yes.")
    claims = s08b.claims_of(answer)
    # "Yes." has no content words worth checking and is dropped.
    assert claims == ["Cholera is caused by bile.",
                      "It is treated with opiates and warm baths."]


def test_refusals_have_no_claims():
    assert s08b.claims_of("NO ANSWER IN THIS EDITION") == []
    assert s08b.claims_of("") == []


def test_agreement_and_kappa():
    gold = [True, True, False, False]
    perfect = s08b.agreement(gold, gold)
    assert perfect["agreement"] == 1.0 and perfect["kappa"] == 1.0
    flipped = s08b.agreement(gold, [not g for g in gold])
    assert flipped["agreement"] == 0.0 and flipped["kappa"] < 0
    always_yes = s08b.agreement(gold, [True] * 4)
    assert always_yes["agreement"] == 0.5 and always_yes["kappa"] == 0.0
    assert always_yes["fp"] == 2 and always_yes["fn"] == 0


class FakeChecker:
    model_id = "fake"

    def __init__(self):
        self.calls = 0

    def entailment(self, pairs):
        self.calls += len(pairs)
        return [1.0 if h.lower() in p.lower() else 0.0 for p, h in pairs]


def test_support_is_the_best_passage_and_is_cached(tmp_path):
    cache = s08b.Cache(tmp_path / "c.jsonl")
    checker = FakeChecker()
    passages = ["Nothing relevant here.", "It is cured by opiates, they say."]
    assert s08b.support(checker, cache, "cured by opiates", passages) == 1.0
    assert s08b.support(checker, cache, "cured by opiates", passages) == 1.0
    assert checker.calls == 2                     # second call came from the cache
    assert s08b.support(checker, cache, "caused by germs", passages) == 0.0


def test_windows_pick_the_sentences_that_match_the_claim():
    passages = ["The weather was fine. Ships sailed. Nothing else happened here.",
                "CHOLERA morbus is a purging. It is cured by opiates. Bile is yellow."]
    ws = s08b.windows("Cholera is cured by opiates", passages, k=1)
    assert len(ws) == 1 and "opiates" in ws[0]


def test_passage_mode_uses_each_passage_whole(tmp_path):
    cache = s08b.Cache(tmp_path / "c.jsonl")
    checker = FakeChecker()
    passages = ["one two three", "four five six"]
    s08b.support(checker, cache, "five", passages, mode="passages")
    assert checker.calls == 2
