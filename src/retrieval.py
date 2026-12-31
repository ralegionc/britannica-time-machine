"""Three ways to search one era: word search, meaning search, and both at once.

`s07` built word search (BM25 over SQLite FTS5) and left the dense arm as a
specification. This module is that arm, and the shared code every later stage
uses to search, so that `s08` answering, the retrieval check and the
faithfulness check all see exactly the same passages for the same method.

Era locking survives the change of method. Word search has one FTS5 table per
era. Meaning search has one embedding matrix per era, in its own file, and a
query against 1771 is scored against the 1771 matrix and nothing else.

**Which embedding model.** On this machine a small transformer encoder
(all-MiniLM-L6-v2, 22M parameters) embeds about 25 passages a second on the
CPU, ONNX or not, quantised or not. The corpus is about a million passages, so a
full transformer index is half a day of compute. A *static* embedding model
(`static-retrieval-mrl-en-v1`) looks each token up in a table and averages, and
runs at about 2,700 passages a second, so the whole twelve-era index is minutes.
It is weaker per passage than a transformer, so the transformer is still used,
but only where it is affordable: to rerank the candidates the cheap methods have
already found (`rerank`). Every arm is measured, so the trade is visible rather
than assumed.

**Hybrid** is reciprocal rank fusion (RRF) of the BM25 and dense rankings:
each document scores the sum of 1 / (60 + rank) over the lists it appears in.
RRF needs no score calibration between methods, which is the point, because a
BM25 score and a cosine similarity are not on any common scale.
"""
from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path

import numpy as np

from common import INTERIM

DENSE_DIR = INTERIM / "dense"
STATIC_MODEL = "sentence-transformers/static-retrieval-mrl-en-v1"
RERANK_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
# The static model is trained so that its first dimensions carry most of the
# signal (Matryoshka). 512 of its 1024 halves the index on disk for a loss the
# model card puts at about one per cent.
STATIC_DIM = 512
RRF_K = 60
POOL = 50          # candidates each arm contributes before fusion or reranking

_WORD = re.compile(r"[A-Za-z][A-Za-z'\-]+")


def model_slug(model_id: str) -> str:
    return model_id.split("/")[-1]


# ------------------------------------------------------------------ word search

def bm25_chunks(con: sqlite3.Connection, era: str, terms: list[str],
                limit: int = POOL * 4) -> list[tuple[int, str, float]]:
    """(chunk_id, doc_id, score) from the era's FTS5 table, best first."""
    if not terms:
        return []
    table = f"fts_{era}_norm"
    query = " OR ".join('"' + t.replace('"', "") + '"' for t in terms)
    try:
        rows = con.execute(f"""
            SELECT c.chunk_id, c.doc_id, bm25({table}) AS score
            FROM {table} f JOIN chunks c ON c.chunk_id = f.rowid
            WHERE {table} MATCH ? ORDER BY score LIMIT ?""",
                           (query, limit)).fetchall()
    except sqlite3.OperationalError:
        return []
    # FTS5's bm25() is negative, more negative is better. Flip it so that every
    # arm returns "higher is better".
    return [(cid, doc, -score) for cid, doc, score in rows]


# --------------------------------------------------------------- meaning search

class Embedder:
    """A sentence-transformers model, loaded once, normalised output."""

    def __init__(self, model_id: str = STATIC_MODEL, max_seq_length: int = 256,
                 threads: int | None = None, truncate_dim: int | None = None):
        import torch
        from sentence_transformers import SentenceTransformer

        torch.set_num_threads(threads or min(8, os.cpu_count() or 4))
        self.model_id = model_id
        if truncate_dim is None and model_id == STATIC_MODEL:
            truncate_dim = STATIC_DIM
        self.model = SentenceTransformer(model_id, device="cpu",
                                         truncate_dim=truncate_dim)
        if hasattr(self.model, "max_seq_length"):
            try:
                self.model.max_seq_length = max_seq_length
            except Exception:  # static models have no sequence limit
                pass

    def encode(self, texts: list[str], batch_size: int = 128) -> np.ndarray:
        vecs = self.model.encode(texts, batch_size=batch_size,
                                 normalize_embeddings=True,
                                 show_progress_bar=False, convert_to_numpy=True)
        return vecs.astype(np.float32)


class DenseIndex:
    """One era's embedding matrix and the chunk ids its rows belong to."""

    def __init__(self, vectors: np.ndarray, chunk_ids: np.ndarray, doc_ids: list[str]):
        assert len(vectors) == len(chunk_ids) == len(doc_ids)
        self.vectors = vectors
        self.chunk_ids = chunk_ids
        self.doc_ids = doc_ids

    @staticmethod
    def paths(era: str, model_id: str = STATIC_MODEL,
              root: Path = DENSE_DIR) -> tuple[Path, Path]:
        d = root / model_slug(model_id)
        return d / f"{era}.npy", d / f"{era}_chunks.npy"

    @classmethod
    def load(cls, con: sqlite3.Connection, era: str, model_id: str = STATIC_MODEL,
             root: Path = DENSE_DIR) -> "DenseIndex":
        vec_path, id_path = cls.paths(era, model_id, root)
        if not vec_path.exists():
            raise FileNotFoundError(f"no dense index for {era}: run s07b")
        # Read once and widen to float32: numpy has no fast float16 matrix
        # product, and a memory-mapped matrix is re-read on every query.
        vectors = np.load(vec_path).astype(np.float32)
        chunk_ids = np.load(id_path)
        lookup = dict(con.execute(
            "SELECT chunk_id, doc_id FROM chunks WHERE era = ? AND variant = 'norm'",
            (era,)))
        return cls(vectors, chunk_ids, [lookup[int(c)] for c in chunk_ids])

    def search(self, qvec: np.ndarray, limit: int = POOL * 4) -> list[tuple[int, str, float]]:
        """(chunk_id, doc_id, cosine) best first. Vectors are pre-normalised."""
        if len(self.vectors) == 0:
            return []
        scores = np.asarray(self.vectors @ qvec.astype(self.vectors.dtype),
                            dtype=np.float32)
        limit = min(limit, len(scores))
        top = np.argpartition(-scores, limit - 1)[:limit]
        top = top[np.argsort(-scores[top])]
        return [(int(self.chunk_ids[i]), self.doc_ids[i], float(scores[i])) for i in top]


# ----------------------------------------------------------------------- fusion

def to_docs(ranked: list[tuple[int, str, float]], k: int) -> list[tuple[str, int, float]]:
    """Collapse a chunk ranking to a document ranking: each doc's best chunk."""
    out, seen = [], set()
    for cid, doc, score in ranked:
        if doc in seen:
            continue
        seen.add(doc)
        out.append((doc, cid, score))
        if len(out) >= k:
            break
    return out


def rrf(rankings: list[list[tuple[str, int, float]]], k: int,
        rrf_k: int = RRF_K) -> list[tuple[str, int, float]]:
    """Reciprocal rank fusion of document rankings.

    The chunk kept for each document is the one from the first list that has the
    document, so a fused hit still points at a concrete passage.
    """
    score: dict[str, float] = {}
    chunk: dict[str, int] = {}
    for ranking in rankings:
        for rank, (doc, cid, _s) in enumerate(ranking, 1):
            score[doc] = score.get(doc, 0.0) + 1.0 / (rrf_k + rank)
            chunk.setdefault(doc, cid)
    order = sorted(score, key=lambda d: (-score[d], d))[:k]
    return [(d, chunk[d], round(score[d], 6)) for d in order]


def rerank(con: sqlite3.Connection, embedder: Embedder, query: str,
           candidates: list[tuple[str, int, float]], k: int) -> list[tuple[str, int, float]]:
    """Re-score candidate documents with a stronger (slower) embedding model."""
    if not candidates:
        return []
    texts = []
    for _doc, cid, _s in candidates:
        row = con.execute("SELECT text FROM chunks WHERE chunk_id = ?", (cid,)).fetchone()
        texts.append(row[0] if row else "")
    qv = embedder.encode([query])[0]
    dv = embedder.encode(texts, batch_size=32)
    sims = dv @ qv
    order = np.argsort(-sims)[:k]
    return [(candidates[i][0], candidates[i][1], float(sims[i])) for i in order]


# ------------------------------------------------------------------- one search

class Searcher:
    """Search any era by any method, loading each era's dense matrix on demand."""

    METHODS = ("bm25", "dense", "hybrid", "rerank")

    def __init__(self, con: sqlite3.Connection, model_id: str = STATIC_MODEL,
                 rerank_model: str | None = None, embedder: Embedder | None = None):
        self.con = con
        self.model_id = model_id
        self._embedder = embedder
        self._reranker = None
        self._rerank_model = rerank_model or RERANK_MODEL
        self._dense: dict[str, DenseIndex] = {}

    @property
    def embedder(self) -> Embedder:
        if self._embedder is None:
            self._embedder = Embedder(self.model_id)
        return self._embedder

    @property
    def reranker(self) -> Embedder:
        if self._reranker is None:
            self._reranker = Embedder(self._rerank_model)
        return self._reranker

    def dense_index(self, era: str) -> DenseIndex:
        if era not in self._dense:
            # One era at a time: callers loop era by era, and the largest matrix
            # is a few hundred megabytes once widened.
            if len(self._dense) >= 1:
                self._dense.pop(next(iter(self._dense)))
            self._dense[era] = DenseIndex.load(self.con, era, self.model_id)
        return self._dense[era]

    def search(self, era: str, method: str, query: str, terms: list[str],
               k: int = 10) -> list[tuple[str, int, float]]:
        """Top-k (doc_id, chunk_id, score) for one era. Nothing crosses eras."""
        if method not in self.METHODS:
            raise ValueError(f"unknown method {method}")
        lexical = to_docs(bm25_chunks(self.con, era, terms), POOL)
        if method == "bm25":
            return lexical[:k]
        qv = self.embedder.encode([query])[0]
        dense = to_docs(self.dense_index(era).search(qv), POOL)
        if method == "dense":
            return dense[:k]
        fused = rrf([lexical, dense], POOL)
        if method == "hybrid":
            return fused[:k]
        return rerank(self.con, self.reranker, query, fused[:30], k)
