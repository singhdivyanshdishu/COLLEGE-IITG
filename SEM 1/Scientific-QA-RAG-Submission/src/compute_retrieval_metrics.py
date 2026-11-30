"""
Compute Recall@K, Precision@K, and MRR@K from QASPER evidence data.

These metrics are computed from the per-question retrieval results by treating
the QASPER gold evidence paragraphs as the relevant set and the retrieved
chunks (in rank order) as the ranked list.

Because QASPER does not provide ranked passage relevance labels (it gives
binary evidence paragraph annotations), we adapt the metrics as follows:

  Recall@K    = fraction of gold evidence items found in the top-K chunks
  Precision@K = fraction of top-K chunks that contain a gold evidence item
  MRR@K       = 1/rank of the first chunk that contains a gold evidence item
                (0 if no relevant chunk in top K)

These are computed per-question then averaged (macro average).

Usage:
    # After running run_ablations.py with --per-question-out:
    python src/compute_retrieval_metrics.py \
        --per-question-csv results/ablations_per_question.csv \
        --out results/metrics.csv

    # Or compute directly from the pipeline (requires indices to be built):
    python src/compute_retrieval_metrics.py \
        --from-pipeline \
        --conditions bm25_only,dense_only,hybrid_rrf,hybrid_rerank \
        --num-samples 150 \
        --out results/metrics.csv
"""

import argparse
import logging
import sys
from pathlib import Path

import pandas as pd
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2] / "RAG-for-Scientific-QA"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


# ── Metrics ──────────────────────────────────────────────────────────────────

def recall_at_k(relevant_found: list, k: int) -> float:
    """
    Recall@K = |relevant in top-K| / |total relevant|

    relevant_found: sorted list of booleans (True = relevant) for each rank position
    """
    if not relevant_found:
        return 0.0
    total_relevant = sum(relevant_found)
    if total_relevant == 0:
        return 0.0
    found_in_k = sum(relevant_found[:k])
    return found_in_k / total_relevant


def precision_at_k(relevant_found: list, k: int) -> float:
    """
    Precision@K = |relevant in top-K| / K

    If fewer than K chunks are returned, divide by the actual number returned.
    """
    top_k = relevant_found[:k]
    if not top_k:
        return 0.0
    return sum(top_k) / len(top_k)


def mrr_at_k(relevant_found: list, k: int) -> float:
    """
    MRR@K = 1 / rank_of_first_relevant  (0 if none in top-K)
    """
    for rank, is_relevant in enumerate(relevant_found[:k], start=1):
        if is_relevant:
            return 1.0 / rank
    return 0.0


def compute_from_pipeline(conditions: list, num_samples: int, seed: int,
                           k_values: list, indices_dir: Path) -> pd.DataFrame:
    """
    Run retrieval for each condition and compute metrics at each K.
    This is the primary path — it runs the live pipeline.
    """
    from run_ablations import run_condition, CONDITIONS, retrieve_bm25_only, retrieve_dense_only, retrieve_hybrid
    from src.evaluation.generate_predictions import fetch_qasper_sample
    from src.evaluation.evaluate_retrieval import evidence_found, _norm, _FLOAT_PREFIX
    from src.run_rag import ScientificRAGPipeline

    logger.info("Loading %d QASPER questions (seed=%d)...", num_samples, seed)
    qa = fetch_qasper_sample(num_samples, seed=seed)

    logger.info("Building pipeline (no LLM)...")
    pipeline = ScientificRAGPipeline(
        dense_index_path=str(indices_dir / "dense.index"),
        dense_meta_path=str(indices_dir / "dense.index.meta"),
        sparse_index_path=str(indices_dir / "sparse.pkl"),
        load_generator=False,
    )
    pipeline.reranker.enable_cache()

    rows = []
    for cname in conditions:
        if cname not in CONDITIONS:
            logger.warning("Unknown condition %s, skipping.", cname)
            continue

        cfg = CONDITIONS[cname]
        logger.info("Computing metrics for condition: %s", cname)

        for item in qa:
            query = item["question"]
            paper_id = item["paper_id"]
            evidence = [e for e in (item.get("evidence") or []) if e and e.strip()]
            if not evidence:
                continue

            # Get ranked docs (up to max K needed)
            max_k = max(k_values)
            try:
                if cname == "bm25_only":
                    docs = retrieve_bm25_only(pipeline, query, paper_id, max_k, 0)
                elif cname == "dense_only":
                    docs = retrieve_dense_only(pipeline, query, paper_id, max_k, 0)
                else:
                    docs = retrieve_hybrid(
                        pipeline, query, paper_id, max_k, 0, cfg["final_ranking"]
                    )
            except Exception as exc:
                logger.warning("Error: %s", exc)
                continue

            # For each retrieved doc, check if it contains any gold evidence
            texts = [d["text"] for d in docs]
            # relevant_at_rank[i] = True if chunk at rank i+1 is relevant
            relevant_at_rank = [
                any(evidence_found(ev, [t]) for ev in evidence)
                for t in texts
            ]

            for k in k_values:
                rows.append({
                    "condition": cname,
                    "question": query,
                    "paper_id": paper_id,
                    "k": k,
                    "recall_at_k": recall_at_k(relevant_at_rank, k),
                    "precision_at_k": precision_at_k(relevant_at_rank, k),
                    "mrr_at_k": mrr_at_k(relevant_at_rank, k),
                    "n_retrieved": len(texts),
                    "n_evidence": len(evidence),
                })

    return pd.DataFrame(rows)


def aggregate(df: pd.DataFrame) -> pd.DataFrame:
    """Macro-average metrics over questions for each (condition, k)."""
    return (
        df.groupby(["condition", "k"])[["recall_at_k", "precision_at_k", "mrr_at_k"]]
        .mean()
        .round(4)
        .reset_index()
        .sort_values(["condition", "k"])
    )


def main():
    parser = argparse.ArgumentParser(description="Compute Recall@K, Precision@K, MRR@K")
    parser.add_argument("--from-pipeline", action="store_true",
                        help="Run live pipeline (requires indices)")
    parser.add_argument("--conditions", default="bm25_only,dense_only,hybrid_rrf,hybrid_rerank",
                        help="Comma-separated list of conditions")
    parser.add_argument("--num-samples", type=int, default=150)
    parser.add_argument("--seed", type=int, default=20260902)
    parser.add_argument("--k-values", default="1,3,5,10,20",
                        help="Comma-separated K values (default: 1,3,5,10,20)")
    parser.add_argument("--indices-dir", default=str(REPO_ROOT / "data" / "indices"))
    parser.add_argument("--per-question-csv", default=None,
                        help="Pre-computed per-question CSV (alternative to --from-pipeline)")
    parser.add_argument("--out", default=str(
        Path(__file__).resolve().parents[1] / "results" / "metrics.csv"))
    args = parser.parse_args()

    k_values = [int(k.strip()) for k in args.k_values.split(",")]
    conditions = [c.strip() for c in args.conditions.split(",")]

    if args.from_pipeline:
        df_raw = compute_from_pipeline(
            conditions, args.num_samples, args.seed,
            k_values, Path(args.indices_dir),
        )
    elif args.per_question_csv:
        logger.info("Loading per-question CSV from %s", args.per_question_csv)
        df_raw = pd.read_csv(args.per_question_csv)
        # Expect columns: condition, question, paper_id, relevant_at_rank (JSON list)
        # This path is for pre-computed results — see run_ablations.py --per-question-out
        raise NotImplementedError(
            "CSV-based metric computation not yet implemented. "
            "Use --from-pipeline to compute directly."
        )
    else:
        parser.error("Either --from-pipeline or --per-question-csv is required.")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Save per-question detail
    per_q_out = out.with_name(out.stem + "_per_question.csv")
    df_raw.to_csv(per_q_out, index=False)
    logger.info("Per-question results saved to %s", per_q_out)

    # Aggregate and save
    df_agg = aggregate(df_raw)
    df_agg.to_csv(out, index=False)
    logger.info("Aggregated metrics saved to %s", out)

    # Print summary table
    print("\n" + "=" * 75)
    print("RETRIEVAL METRICS (macro-averaged)")
    print("=" * 75)
    # Pivot for readability: rows = condition, columns = metric @ K
    for cname in conditions:
        sub = df_agg[df_agg["condition"] == cname]
        if sub.empty:
            continue
        print(f"\n{cname}:")
        print(sub[["k", "recall_at_k", "precision_at_k", "mrr_at_k"]].to_string(index=False))

    # Also print the K=5 comparison across conditions
    df_k5 = df_agg[df_agg["k"] == 5].copy()
    if not df_k5.empty:
        print("\n" + "-" * 60)
        print("Summary at K=5:")
        print(df_k5[["condition", "recall_at_k", "precision_at_k", "mrr_at_k"]].to_string(index=False))


if __name__ == "__main__":
    main()
