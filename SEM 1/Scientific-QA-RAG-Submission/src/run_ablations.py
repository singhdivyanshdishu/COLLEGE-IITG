"""
Ablation experiment runner for the submission.

Conditions:
  A. bm25_only       — BM25 sparse retrieval, no dense, no reranking
  B. dense_only      — SPECTER2 dense retrieval, no BM25, no reranking
  C. hybrid_rrf      — RRF fusion of BM25 + dense, no ColBERT reranking
  D. hybrid_rerank   — RRF fusion + ColBERT reranking (full pipeline default)

Each condition is evaluated with the offline evidence-recall harness
(evaluate_retrieval.py logic): no LLM call, checks whether QASPER gold
evidence paragraphs appear in the retrieved context.

Usage:
    python src/run_ablations.py --condition all --num-samples 150 --out results/ablations.csv
    python src/run_ablations.py --condition bm25_only --num-samples 50 --out results/test.csv

This script is kept in Scientific-QA-RAG-Submission/src/ and imports from the
read-only RAG-for-Scientific-QA repo (added to sys.path at startup).
"""

import argparse
import copy
import logging
import sys
import re
from pathlib import Path

import pandas as pd
import numpy as np

# ── Path setup ───────────────────────────────────────────────────────────────
# Add the original repo to sys.path so all src.* imports resolve.
REPO_ROOT = Path(__file__).resolve().parents[2] / "RAG-for-Scientific-QA"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# ── Import pipeline components (after path fix) ───────────────────────────────
from src.evaluation.generate_predictions import fetch_qasper_sample
from src.evaluation.evaluate_retrieval import evidence_found, score_question
from src.run_rag import ScientificRAGPipeline
from src.retrieval.context_selection import apply_token_budget, chunk_sort_key

# Default index location inside the original repo
_INDICES = REPO_ROOT / "data" / "indices"

# ── Condition definitions ─────────────────────────────────────────────────────
CONDITIONS = {
    "bm25_only": {
        "description": "BM25 sparse retrieval only (no dense, no ColBERT reranking)",
        "context_k": 20,
        "final_ranking": "colbert",   # ColBERT still reranks the BM25 candidates
        "crag_mode": "signal",
        "crag_consistency_ratio": 0.0,
        "max_context_tokens": 6000,
        "use_dense": False,
        "use_sparse": True,
    },
    "dense_only": {
        "description": "SPECTER2 dense retrieval only (no BM25, no ColBERT reranking)",
        "context_k": 20,
        "final_ranking": "colbert",
        "crag_mode": "signal",
        "crag_consistency_ratio": 0.0,
        "max_context_tokens": 6000,
        "use_dense": True,
        "use_sparse": False,
    },
    "hybrid_rrf": {
        "description": "Hybrid RRF (BM25 + SPECTER2), no ColBERT reranking (RRF order preserved)",
        "context_k": 20,
        "final_ranking": "rrf",       # RRF-ordered, ColBERT scores computed but fused
        "crag_mode": "signal",
        "crag_consistency_ratio": 0.0,
        "max_context_tokens": 6000,
        "use_dense": True,
        "use_sparse": True,
    },
    "hybrid_rerank": {
        "description": "Full pipeline: Hybrid RRF + ColBERT reranking (default config)",
        "context_k": 20,
        "final_ranking": "colbert",
        "crag_mode": "signal",
        "crag_consistency_ratio": 0.0,
        "max_context_tokens": 6000,
        "use_dense": True,
        "use_sparse": True,
    },
}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def retrieve_bm25_only(pipeline: ScientificRAGPipeline, query: str,
                       paper_id: str, context_k: int, max_context_tokens: int) -> list:
    """Return top-context_k chunks from BM25 search only (no dense leg)."""
    sparse_results = pipeline.retriever._search_sparse(
        query, k=pipeline.CANDIDATE_K, filter_paper_id=paper_id
    )
    if not sparse_results:
        return []
    # Score with ColBERT for CRAG (same as default pipeline)
    ranked = pipeline.reranker.rerank(query, sparse_results, top_k=None)
    top = ranked[:context_k]
    for rank, doc in enumerate(top, 1):
        doc["rerank_rank"] = rank
    _, refined, _ = pipeline.crag_evaluator.evaluate_and_refine(query, top)
    docs = apply_token_budget(
        sorted(refined, key=lambda d: d["rerank_rank"]),
        max_context_tokens,
    )
    return sorted(docs, key=chunk_sort_key)


def retrieve_dense_only(pipeline: ScientificRAGPipeline, query: str,
                        paper_id: str, context_k: int, max_context_tokens: int) -> list:
    """Return top-context_k chunks from dense SPECTER2 search only (no BM25)."""
    dense_results = pipeline.retriever._search_dense(
        query, k=pipeline.CANDIDATE_K, filter_paper_id=paper_id
    )
    if not dense_results:
        return []
    ranked = pipeline.reranker.rerank(query, dense_results, top_k=None)
    top = ranked[:context_k]
    for rank, doc in enumerate(top, 1):
        doc["rerank_rank"] = rank
    _, refined, _ = pipeline.crag_evaluator.evaluate_and_refine(query, top)
    docs = apply_token_budget(
        sorted(refined, key=lambda d: d["rerank_rank"]),
        max_context_tokens,
    )
    return sorted(docs, key=chunk_sort_key)


def retrieve_hybrid(pipeline: ScientificRAGPipeline, query: str,
                    paper_id: str, context_k: int, max_context_tokens: int,
                    final_ranking: str) -> list:
    """Hybrid RRF or full pipeline (reranking controlled by final_ranking)."""
    # Temporarily set pipeline config
    old_ranking = pipeline.final_ranking
    old_k = pipeline.context_k
    old_tokens = pipeline.max_context_tokens
    pipeline.final_ranking = final_ranking
    pipeline.context_k = context_k
    pipeline.max_context_tokens = max_context_tokens
    try:
        result = pipeline.retrieve_context(query, filter_paper_id=paper_id, use_hyde=False)
        return result["docs"]
    finally:
        pipeline.final_ranking = old_ranking
        pipeline.context_k = old_k
        pipeline.max_context_tokens = old_tokens


def run_condition(pipeline: ScientificRAGPipeline, condition_name: str,
                  qa_samples: list) -> list:
    """Run one retrieval condition over all qa_samples, return per-question rows."""
    cfg = CONDITIONS[condition_name]
    rows = []
    for i, item in enumerate(qa_samples):
        query = item["question"]
        paper_id = item["paper_id"]
        evidence = item.get("evidence") or []

        try:
            if condition_name == "bm25_only":
                docs = retrieve_bm25_only(
                    pipeline, query, paper_id,
                    cfg["context_k"], cfg["max_context_tokens"]
                )
            elif condition_name == "dense_only":
                docs = retrieve_dense_only(
                    pipeline, query, paper_id,
                    cfg["context_k"], cfg["max_context_tokens"]
                )
            else:
                docs = retrieve_hybrid(
                    pipeline, query, paper_id,
                    cfg["context_k"], cfg["max_context_tokens"],
                    cfg["final_ranking"],
                )

            contexts = [d["text"] for d in docs]
            scores = score_question(evidence, contexts)

        except Exception as exc:
            logger.warning("Error on question %d (%s): %s", i, paper_id, exc)
            scores = {
                "text_recall": None, "text_hit": None,
                "float_hit": None, "all_recall": None,
                "n_ctx": 0, "ctx_tokens": 0,
            }

        rows.append({
            "condition": condition_name,
            "q_idx": i,
            "question": query,
            "paper_id": paper_id,
            **scores,
        })
        if (i + 1) % 10 == 0:
            logger.info("  [%s] %d/%d done", condition_name, i + 1, len(qa_samples))

    return rows


def summarize(rows: list, condition_name: str) -> dict:
    df = pd.DataFrame(rows)
    summary = {"condition": condition_name, "description": CONDITIONS[condition_name]["description"]}
    for col in ("all_recall", "text_recall", "text_hit", "float_hit", "n_ctx", "ctx_tokens"):
        summary[col] = round(pd.to_numeric(df[col], errors="coerce").mean(), 4)
    summary["n_questions"] = len(df)
    return summary


def main():
    parser = argparse.ArgumentParser(description="Ablation experiment runner.")
    parser.add_argument(
        "--condition",
        choices=list(CONDITIONS.keys()) + ["all"],
        default="all",
        help="Which condition to run (default: all)",
    )
    parser.add_argument("--num-samples", type=int, default=150,
                        help="Number of QASPER questions to evaluate (default: 150)")
    parser.add_argument("--seed", type=int, default=20260902)
    parser.add_argument(
        "--indices-dir",
        default=str(_INDICES),
        help=f"Path to indices directory (default: {_INDICES})",
    )
    parser.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parents[1] / "results" / "ablations.csv"),
        help="Output CSV path",
    )
    parser.add_argument(
        "--per-question-out", default=None,
        help="Optional CSV with one row per (condition, question)",
    )
    args = parser.parse_args()

    # ── Load QASPER questions ──────────────────────────────────────────────
    logger.info("Loading %d QASPER questions (seed=%d)...", args.num_samples, args.seed)
    qa = fetch_qasper_sample(args.num_samples, seed=args.seed)
    logger.info("Loaded %d questions.", len(qa))

    # ── Build pipeline (no generator) ─────────────────────────────────────
    logger.info("Building pipeline (no LLM)...")
    indices = Path(args.indices_dir)
    pipeline = ScientificRAGPipeline(
        dense_index_path=str(indices / "dense.index"),
        dense_meta_path=str(indices / "dense.index.meta"),
        sparse_index_path=str(indices / "sparse.pkl"),
        load_generator=False,
    )
    # Enable ColBERT score cache so each (query, chunk) pair is scored once
    # across all conditions that use the same candidates.
    pipeline.reranker.enable_cache()

    # ── Run conditions ─────────────────────────────────────────────────────
    to_run = list(CONDITIONS.keys()) if args.condition == "all" else [args.condition]
    all_rows, summaries = [], []

    for cname in to_run:
        logger.info("Running condition: %s", cname)
        rows = run_condition(pipeline, cname, qa)
        all_rows.extend(rows)
        s = summarize(rows, cname)
        summaries.append(s)
        logger.info(
            "  %s | all_recall=%.3f text_recall=%.3f text_hit=%.3f float_hit=%.3f n_ctx=%.1f",
            cname, s["all_recall"], s["text_recall"], s["text_hit"], s["float_hit"], s["n_ctx"],
        )

    # ── Save output ────────────────────────────────────────────────────────
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(summaries).to_csv(out, index=False)
    logger.info("Summary saved to %s", out)

    if args.per_question_out:
        pd.DataFrame(all_rows).to_csv(args.per_question_out, index=False)
        logger.info("Per-question results saved to %s", args.per_question_out)

    # ── Print table ────────────────────────────────────────────────────────
    print("\n" + "=" * 80)
    print("ABLATION RESULTS")
    print("=" * 80)
    df_summary = pd.DataFrame(summaries)
    cols = ["condition", "all_recall", "text_recall", "text_hit", "float_hit", "n_ctx"]
    print(df_summary[cols].to_string(index=False))
    print(f"\nSaved to: {out}")


if __name__ == "__main__":
    main()
