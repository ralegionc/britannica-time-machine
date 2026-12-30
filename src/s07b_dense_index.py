"""Meaning search: one embedding matrix per era, next to s07's word search.

Every normalised chunk `s07` indexed for word search is embedded with a small
static embedding model and stored as one float16 matrix per era, with the chunk
ids alongside, under data/interim/dense/<model>/. Era locking is the same as for
FTS5: a separate file per era, and nothing that searches 1771 ever opens 1860.

See retrieval.py for why the full index uses a static model rather than a
transformer, and for how the two are combined.

    python src/s07b_dense_index.py                # every era
    python src/s07b_dense_index.py --eras 1771,1911
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
import time

import numpy as np

from common import ERAS, INTERIM, get_logger
from retrieval import STATIC_MODEL, DenseIndex, Embedder

log = get_logger("s07b")

CHUNKS_DB = INTERIM / "chunks.sqlite"
# Static models have no sequence limit and cost the same per token whatever the
# length, but the long tail of a 1,500 character chunk only dilutes the average.
MAX_CHARS = 1200
BATCH = 2048


def embed_era(con: sqlite3.Connection, embedder: Embedder, era: str,
              force: bool = False) -> int:
    vec_path, id_path = DenseIndex.paths(era, embedder.model_id)
    if vec_path.exists() and not force:
        log.info("%-7s already embedded, skipping (--force to redo)", era)
        return 0
    vec_path.parent.mkdir(parents=True, exist_ok=True)
    cur = con.execute("""SELECT chunk_id, text FROM chunks
                         WHERE era = ? AND variant = 'norm' ORDER BY chunk_id""", (era,))
    ids, parts = [], []
    t0 = time.time()
    while True:
        rows = cur.fetchmany(BATCH)
        if not rows:
            break
        ids += [r[0] for r in rows]
        parts.append(embedder.encode([r[1][:MAX_CHARS] for r in rows],
                                     batch_size=256).astype(np.float16))
    if not ids:
        log.warning("%-7s has no chunks", era)
        return 0
    vectors = np.concatenate(parts)
    np.save(vec_path, vectors)
    np.save(id_path, np.asarray(ids, dtype=np.int64))
    log.info("%-7s %8d chunks embedded in %5.0fs  -> %s", era, len(ids),
             time.time() - t0, vec_path)
    return len(ids)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=STATIC_MODEL)
    ap.add_argument("--eras", default="", help="comma separated subset, default all")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if not CHUNKS_DB.exists():
        raise SystemExit("no chunks: run s07 first")
    con = sqlite3.connect(CHUNKS_DB, timeout=120)
    have = {e for (e,) in con.execute(
        "SELECT DISTINCT era FROM chunks WHERE variant = 'norm'")}
    eras = [e for e in ERAS if e in have]
    if args.eras:
        wanted = {e.strip() for e in args.eras.split(",")}
        eras = [e for e in eras if e in wanted]
    embedder = Embedder(args.model)
    total = sum(embed_era(con, embedder, era, args.force) for era in eras)
    log.info("%d chunks embedded with %s", total, args.model)
    return 0


if __name__ == "__main__":
    sys.exit(main())
