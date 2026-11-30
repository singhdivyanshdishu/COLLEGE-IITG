# Experiment Log
## Scientific QA with RAG — QASPER Pipeline

**Project:** Scientific QA with Retrieval-Augmented Generation: A Hybrid Retrieval → Reranking → Grounded Generation Pipeline  
**Deadline:** October 31, 2026, 23:59  
**Log started:** 2026-10-30

---

## Environment

| Item | Value |
|------|-------|
| Machine | CPU-only laptop (no GPU) |
| OS | Linux |
| Python | 3.10.22 (via uv) |
| uv | 0.13.0 |
| Repository | `/home/dishughost/RAG-for-Scientific-QA` (HEAD: `47d4415`) |
| Deliverables | `/home/dishughost/Scientific-QA-RAG-Submission/` |
| FAISS | faiss-cpu (pip) |
| LLM backend | ollama (CPU) |

---

## Setup Steps Completed

- [ ] `uv python install 3.10.22`
- [ ] `uv venv --python 3.10.22 .venv` (inside repo)
- [ ] `uv pip install -r requirements.txt`
- [ ] `uv pip install faiss-cpu`
- [ ] NLTK data downloaded
- [ ] ollama installed and model pulled
- [ ] Indices built (`python -m src.pipeline_ingest`)
- [ ] Smoke test passed

---

## Experiment Runs

### Run 1 — Smoke Test (environment check)

| Field | Value |
|-------|-------|
| Date | TBD |
| Command | `python -c "from src.retrieval.chunking import QasperChunker; ..."` |
| Outcome | TBD |
| Notes | |

---

### Run 2 — Index Build

| Field | Value |
|-------|-------|
| Date | TBD |
| Command | `python -m src.pipeline_ingest` |
| Duration | TBD |
| Papers indexed | TBD (1585 train papers) |
| Total chunks | TBD |
| Chunk breakdown | abstract: TBD, text: TBD, table: TBD, figure: TBD |
| Index sizes | dense.index: TBD MB, sparse.pkl: TBD MB |
| Outcome | TBD |

---

### Run 3 — Retrieval Evaluation Grid (offline, no LLM)

| Field | Value |
|-------|-------|
| Date | TBD |
| Command | `python -m src.evaluation.evaluate_retrieval --num-samples 150 --seed 20260902 --out results/retrieval_eval.csv` |
| Duration | TBD |
| Questions | 150 |
| Seed | 20260902 |
| Output | `results/retrieval_eval.csv` |
| Outcome | TBD |

Results table (to be filled):

| Config | all_recall | text_recall | text_hit | float_hit | n_ctx | ctx_tokens |
|--------|-----------|-------------|----------|-----------|-------|------------|
| baseline | — | — | — | — | — | — |
| default | — | — | — | — | — | — |
| k10_colbert_signal | — | — | — | — | — | — |
| k20_colbert_signal | — | — | — | — | — | — |
| k20_rrf_signal | — | — | — | — | — | — |

---

### Run 4 — Ablation Experiments (A–D conditions)

| Field | Value |
|-------|-------|
| Date | TBD |
| Command | `python src/run_ablations.py --condition all --num-samples 150 --out results/ablations.csv` |
| Duration | TBD |
| Output | `results/ablations.csv` |

Ablation results (to be filled after run):

| Condition | Description | all_recall | text_recall | text_hit | float_hit |
|-----------|-------------|-----------|-------------|----------|-----------|
| A — bm25_only | BM25 only | — | — | — | — |
| B — dense_only | SPECTER2 only | — | — | — | — |
| C — hybrid_rrf | RRF fusion, no rerank | — | — | — | — |
| D — hybrid_rerank | RRF + ColBERT rerank | — | — | — | — |

---

### Run 5 — Retrieval Metrics (Recall@K, Precision@K, MRR@K)

| Field | Value |
|-------|-------|
| Date | TBD |
| Command | `python src/compute_retrieval_metrics.py --from-pipeline --conditions bm25_only,dense_only,hybrid_rrf,hybrid_rerank --num-samples 150 --out results/metrics.csv` |
| K values | 1, 3, 5, 10, 20 |
| Output | `results/metrics.csv` |

Metrics at K=5 (to be filled):

| Condition | Recall@5 | Precision@5 | MRR@5 |
|-----------|---------|------------|-------|
| A — bm25_only | — | — | — |
| B — dense_only | — | — | — |
| C — hybrid_rrf | — | — | — |
| D — hybrid_rerank | — | — | — |

---

### Run 6 — Generation (ollama, optional)

| Field | Value |
|-------|-------|
| Date | TBD |
| Command | `GENERATOR_BACKEND=ollama python -m src.evaluation.generate_predictions --num-samples 50 --out results/predictions_ollama.csv` |
| Model | TBD (e.g., llama3.2:3b) |
| Duration | TBD |
| Output | `results/predictions_ollama.csv` |
| Outcome | TBD |

---

## Published Results (from the repository)

These are the results achieved in the original evaluation run (150 questions, 128 scored,
GPU environment, Lightning Studio, L40S 46GB VRAM). Used as reference point.

| Metric | Score |
|--------|-------|
| Context Precision | 0.5645 |
| Context Recall | 0.3902 |
| Faithfulness | 0.7160 |
| Answer Relevancy | 0.5879 |
| Answer Correctness | 0.4668 |
| ALCE Citation Precision | 0.6542 |
| ALCE Citation Recall | 0.6740 |
| ALCE Citation F1 | 0.6556 |

---

## Known Issues and Decisions

1. **No GPU on this machine.** Ingestion (SPECTER2 encoding) will be slow on CPU (~2-6h).
   Retrieval evaluation (stages 1-3) is feasible. Full generation evaluation requires ollama.

2. **QASPER eval metric vs Recall@K/Precision@K/MRR@K.** The repo uses gold evidence
   paragraph matching, not a ranked-list P/R/MRR. `compute_retrieval_metrics.py` adds
   rank-aware metrics by treating gold evidence items as the relevant set and counting
   whether they appear in top-K retrieved chunks.

3. **Float evidence (tables/figures).** 40% of QASPER questions need table/figure evidence.
   The chunker indexes these by caption only unless `data/table_bodies.json` is present
   (requires arXiv LaTeX download). Table captions alone partially help.

4. **configs/default.yaml is empty.** All hyperparameters are hardcoded in `run_rag.py`.
   This is fine — it means there is one authoritative source of defaults.
