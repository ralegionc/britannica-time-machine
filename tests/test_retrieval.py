"""Tests for the three search methods, with a toy corpus and no model download."""
import sqlite3
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import retrieval as r  # noqa: E402

CORPUS = {
    "1771": [
        ("1771:a:1", "CONSUMPTION", "CONSUMPTION, a wasting of the lungs with a hectic fever."),
        ("1771:a:2", "CHOLERA", "CHOLERA morbus, a purging and vomiting of bile."),
        ("1771:a:3", "BILE", "BILE, a yellow bitter liquor separated in the liver."),
    ],
    "1911": [
        ("1911:Tuberculosis", "Tuberculosis", "TUBERCULOSIS, a disease caused by the tubercle bacillus."),
        ("1911:Cholera", "Cholera", "CHOLERA, an infection caused by the comma bacillus."),
    ],
}


class ToyEmbedder:
    """Bag of words over a fixed vocabulary, with two words deliberately merged.

    'tuberculosis' and 'consumption' share a dimension, which is the one thing a
    meaning model does that word search cannot: match a renamed subject.
    """
    model_id = "toy"
    VOCAB = ["consumption", "lungs", "cholera", "bile", "bacillus", "liver", "fever"]
    SAME = {"tuberculosis": "consumption"}

    def encode(self, texts, batch_size=0):
        out = np.zeros((len(texts), len(self.VOCAB)), dtype=np.float32)
        for i, t in enumerate(texts):
            for w in t.lower().replace(",", " ").replace(".", " ").split():
                w = self.SAME.get(w, w)
                if w in self.VOCAB:
                    out[i, self.VOCAB.index(w)] += 1
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)


def build(tmp_path):
    con = sqlite3.connect(":memory:")
    con.execute("""CREATE TABLE chunks (chunk_id INTEGER PRIMARY KEY, era TEXT,
                   variant TEXT, doc_id TEXT, headword TEXT, seq INTEGER, text TEXT)""")
    emb = ToyEmbedder()
    for era, docs in CORPUS.items():
        for doc, head, text in docs:
            con.execute("INSERT INTO chunks (era, variant, doc_id, headword, seq, text) "
                        "VALUES (?,?,?,?,0,?)", (era, "norm", doc, head, text))
        con.execute(f"CREATE VIRTUAL TABLE fts_{era}_norm USING fts5(text, "
                    "content='chunks', content_rowid='chunk_id')")
        con.execute(f"INSERT INTO fts_{era}_norm(rowid, text) SELECT chunk_id, text "
                    "FROM chunks WHERE era = ?", (era,))
        rows = con.execute("SELECT chunk_id, text FROM chunks WHERE era = ? "
                           "ORDER BY chunk_id", (era,)).fetchall()
        vec_path, id_path = r.DenseIndex.paths(era, "toy", tmp_path)
        vec_path.parent.mkdir(parents=True, exist_ok=True)
        np.save(vec_path, emb.encode([t for _c, t in rows]).astype(np.float16))
        np.save(id_path, np.array([c for c, _t in rows]))
    searcher = r.Searcher(con, model_id="toy", embedder=emb)
    searcher._dense = {era: r.DenseIndex.load(con, era, "toy", tmp_path) for era in CORPUS}
    return con, searcher


def test_word_search_misses_a_renamed_subject(tmp_path):
    _con, s = build(tmp_path)
    hits = s.search("1771", "bm25", "What causes tuberculosis?", ["tuberculosis"])
    assert hits == []


def test_meaning_search_finds_a_renamed_subject(tmp_path):
    _con, s = build(tmp_path)
    hits = s.search("1771", "dense", "What causes tuberculosis?", ["tuberculosis"], k=1)
    assert hits[0][0] == "1771:a:1"


def test_hybrid_keeps_what_either_arm_found(tmp_path):
    _con, s = build(tmp_path)
    hits = [d for d, _c, _s in s.search("1771", "hybrid", "cholera bile",
                                         ["cholera", "bile"], k=3)]
    assert hits[0] in ("1771:a:2", "1771:a:3")
    assert {"1771:a:2", "1771:a:3"} <= set(hits)


def test_no_method_crosses_the_era_boundary(tmp_path):
    _con, s = build(tmp_path)
    for method in ("bm25", "dense", "hybrid"):
        for era in CORPUS:
            hits = s.search(era, method, "cholera bacillus bile", ["cholera", "bacillus"])
            assert hits and all(d.startswith(era + ":") for d, _c, _s in hits)


def test_rrf_rewards_agreement():
    a = [("x", 1, 0.0), ("y", 2, 0.0), ("z", 3, 0.0)]
    b = [("y", 5, 0.0), ("w", 6, 0.0)]
    fused = r.rrf([a, b], k=4)
    assert fused[0][0] == "y"                     # in both lists
    assert {d for d, _c, _s in fused} == {"x", "y", "z", "w"}
    assert dict((d, c) for d, c, _s in fused)["y"] == 2   # chunk from the first list


def test_to_docs_keeps_each_documents_best_chunk():
    ranked = [(10, "a", 3.0), (11, "a", 2.0), (12, "b", 1.0)]
    assert r.to_docs(ranked, 5) == [("a", 10, 3.0), ("b", 12, 1.0)]


def test_unknown_method_is_refused(tmp_path):
    _con, s = build(tmp_path)
    try:
        s.search("1771", "magic", "q", ["q"])
    except ValueError:
        return
    raise AssertionError("expected ValueError")
