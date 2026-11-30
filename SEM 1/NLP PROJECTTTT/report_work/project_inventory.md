# Project Inventory — ResearchGPT

**Source inspection date:** 2026-11-06  
**Project root:** `/home/dishughost/NLP PROJECTTTT/`

---

## 1. Root-level files

| File | Size | Purpose |
|------|------|---------|
| `nlp-project-ffiinnaall.ipynb` | 1.04 MB | Primary Jupyter notebook. Contains all code, markdown commentary, and executed cell outputs. 45 cells, cells 0–43 executed, cell 44 empty. |
| `deliverables_reference/acl2023.docx` | 71 KB | Official ACL 2023 Word formatting template. |

---

## 2. Experimental outputs — `scientific_qa_rag_full_train/`

All files were produced during a single Kaggle GPU session (Tesla T4 ×2, CUDA 12.8, Python 3.13). Timestamps confirm sequential execution on 2026-11-05.

### 2a. Configuration and environment

| File | Size | Contents |
|------|------|---------|
| `config.json` | 701 B | Full CONFIG dict: dataset=allenai/qasper, split=train, seed=42, chunk_max_tokens=500, overlap=0.1, bm25_top_k=100, dense_top_k=100, rrf_k0=60, primary_k=5, eval_ks=[1,3,5,10] |
| `environment.json` | 1.0 KB | Python 3.13.15, Kaggle=True, 2×Tesla T4 (14.56 GB), torch 2.11.0+cu128, transformers 5.16.1, sentence_transformers 5.7.0, numpy 2.1.3. Note: rank_bm25 listed as NOT INSTALLED (checked before Cell 11 installs it). faiss, adapters, ragatouille all NOT INSTALLED throughout. |

### 2b. Dataset and corpus artifacts

| File | Size | Contents |
|------|------|---------|
| `corpus_manifest.json` | 502 B | 888 papers, 54,388 chunks, split=train, chunk types: abstract(888), text(46943), figure(2926), table(3631) |
| `corpus_chunks.json` | 64.3 MB | All 54,388 chunk objects with chunk_id, paper_id, title, section_name, chunk_type, position, text, original_text |
| `evaluation_questions_snapshot.json` | 352 KB | 2,593 evaluation questions with question text, paper_id, index |
| `evidence_coverage.json` | 1.0 KB | 2,593 total questions, 2,240 evidence-bearing, 271 unanswerable, 100% evidence-to-chunk mapping success |

### 2c. Retrieval artifacts

| File | Size | Contents |
|------|------|---------|
| `bm25_rankings.pkl` | 29.8 MB | BM25 per-question ranked chunk lists (2,593 questions) |
| `bm25_metrics.pkl` | 783 KB | BM25 retrieval metrics (all K values, coverage 0.99, avg 36.4 chunks retrieved) |
| `dense_embeddings_minilm.npy` | 79.7 MB | MiniLM corpus embeddings: shape (54388, 384), float32 |
| `dense_embeddings_minilm_metadata.pkl` | 248 B | Model=all-MiniLM-L6-v2, dim=384, n_chunks=54388, corpus fingerprint |
| `dense_rankings.pkl` | 36.2 MB | MiniLM dense ranked lists (2,593 questions) |
| `dense_metrics.pkl` | 1.0 KB | MiniLM retrieval metrics (R@5=0.4057, nDCG@5=0.3102) |
| `dense_embeddings_mpnet.npy` | 159.4 MB | MPNet corpus embeddings: shape (54388, 768), float32 |
| `dense_embeddings_mpnet_metadata.pkl` | 249 B | Model=all-mpnet-base-v2, dim=768, n_chunks=54388 |
| `dense_rankings_all_mpnet_base_v2.pkl` | 36.1 MB | MPNet dense ranked lists (2,593 questions) |
| `dense_metrics_mpnet.pkl` | 1.0 KB | MPNet retrieval metrics (R@5=0.3194, nDCG@5=0.2386) |
| `rrf_bm25_minilm_rankings.pkl` | 37.8 MB | RRF fusion rankings: BM25+MiniLM (2,593 questions) |
| `rrf_bm25_mpnet_rankings.pkl` | 37.8 MB | RRF fusion rankings: BM25+MPNet (2,593 questions) |
| `rrf_metrics.pkl` | 1.2 KB | RRF metrics for both branches (BM25+MiniLM: R@5=0.4786; BM25+MPNet: R@5=0.4465) |
| `reranked_bm25_minilm_rankings.pkl` | 39.3 MB | Cross-encoder reranked lists: MiniLM branch (2,593 questions) |
| `reranked_bm25_mpnet_rankings.pkl` | 39.3 MB | Cross-encoder reranked lists: MPNet branch (2,593 questions) |
| `cross_encoder_retrieval_metrics.pkl` | 1.9 KB | CE metrics for both branches (MiniLM: R@5=0.544, nDCG@5=0.4239; MPNet: R@5=0.5436, nDCG@5=0.4237) |

### 2d. Generation artifacts

| File | Size | Contents |
|------|------|---------|
| `grounded_qa_minilm_hybrid_1000.json` | 37.7 MB | Full generation output: 2,593 records (2,322 GENERATED + 271 DATASET_UNANSWERABLE), with selected_sources, answer, reference_answers |
| `grounded_qa_minilm_hybrid_1000_checkpoint.json` | 37.5 MB | Intermediate checkpoint (same structure, slightly fewer completed at snapshot) |
| `answer_metrics_minilm_hybrid_1000.csv` | 139 KB | Per-question EM and token F1 scores for 2,322 generated answers |
| `end_to_end_question_metrics_minilm_hybrid_1000.csv` | 346 KB | Per-question metrics including generation_status, EM, F1, reference types |
| `end_to_end_summary_minilm_hybrid_1000.json` | 2.1 KB | Summary: EM=0.0827, F1=0.1975, citation_presence=0.0228, evidence_hit_rate=0.6741 |
| `generation_results_summary.json` | 249 B | Total=2593, generated=2322, unanswerable=271, avg_sources=5.46, avg_tokens=920.8 |
| `generation_status_distribution.csv` | 53 B | GENERATED=2322, DATASET_UNANSWERABLE=271 |
| `citation_semantic_review_hybrid_1000.json` | 133 KB | 50-item sample for manual semantic citation review (random seed=42) |

### 2e. NLI verification artifacts

| File | Size | Contents |
|------|------|---------|
| `grounded_qa_minilm_hybrid_1000_nli_smoke.json` | 64.7 KB | NLI smoke test on 10 questions (Section 10D / Cell 29) |
| `grounded_qa_minilm_hybrid_1000_nli_full.json` | 17.0 MB | Full NLI verification on 2,322 eligible questions (Section 10D.2) |
| `nli_final_verification_report.json` | 2.9 KB | Aggregate NLI: supported=1089, contradicted=4, unsupported=1383, support_rate=0.4398 |
| `nli_claim_level_verification.csv` | 1.06 MB | Per-claim NLI data: question_idx, claim, hypothesis, status, scores, citation_ids |
| `nli_question_level_verification.csv` | 305 KB | Per-question NLI aggregates: supported/contradicted/unsupported claim counts |
| `nli_evidence_score_details.csv` | 10.1 MB | Full evidence-passage NLI score matrix for all claim-passage pairs |
| `nli_score_distribution.csv` | 880 B | Score distribution statistics for entailment/contradiction/neutral |

### 2f. Comparative retrieval evaluation

| File | Size | Contents |
|------|------|---------|
| `retrieval_model_comparison.csv` | 832 B | 7-method comparison table: Rank, Method, Questions(2593), Recall@1/3/5/10, Precision@5, MRR@5, nDCG@5, AvgRetrieved |
| `retrieval_model_comparison_summary.json` | 9.7 KB | Full per-method metric detail for all 7 methods, all K values, both all-questions and evidence-only subsets |
| `retrieval_model_per_question_metrics.json` | 13.1 MB | Per-question metrics for all 7 methods (2,593 × 7) |

### 2g. RAG report files

| File | Size | Contents |
|------|------|---------|
| `comprehensive_rag_hybrid_metrics.csv` | 2.5 KB | Structured metrics: Generation, Answer Quality, Citation Quality, Abstention, Evidence Coverage, Context Statistics |
| `comprehensive_rag_hybrid_report.json` | 5.8 KB | Full RAG report including historical baseline reference (marked NOT_DIRECTLY_COMPARABLE) |
| `researchgpt_final_project_summary.json` | 1.6 KB | Top-level project summary |
| `researchgpt_visual_comparison_data.json` | 3.6 KB | Data backing the visualization plots |

### 2h. Validation and final summary

| File | Size | Contents |
|------|------|---------|
| `final_validation_report.json` | 12.2 KB | 102 tests: 95 PASS, 7 FAIL. Failures: question IDs missing (1), MPNet/RRF/CE variable lookup failures at validation time (6 — NOT missing data). |
| `final_validation_report.csv` | 5.2 KB | CSV version of validation report |
| `execution_log.txt` | 3.3 KB | High-level execution summary matching researchgpt_final_project_summary.json |

### 2i. Visualization files

| File | Size | Contents |
|------|------|---------|
| `comparison_01_retrieval_performance.png` | 135 KB | Horizontal bar chart: 3 panels (Recall@5, nDCG@5, MRR@5) for all 7 methods. Values confirmed match CSV. |
| `comparison_05_nli_verification.png` | 60.8 KB | Bar chart: Supported=1089, Contradicted=4, Unsupported=1383 |
| `retrieval_comparison.png` | 151 KB | Vertical bar chart: same 7-method comparison (Recall@5, nDCG@5, MRR@5) |

---

## 3. Notes on missing or absent items

- No SPECTER2 embeddings — substituted by MiniLM/MPNet (Cell 0 documents the substitution, Cell 26 makes it explicit)
- No ColBERT reranking — substituted by cross-encoder/ms-marco-MiniLM-L-6-v2 (Cell 19 markdown labels it "Optional ColBERT Reranking"; Cell 20 implements cross-encoder)
- No FAISS index — retrieval is pure cosine similarity via numpy dot products; faiss listed as NOT INSTALLED
- No baseline_vs_hybrid_comparison.csv — baseline had 400 questions vs. 2,593 in full experiment; not directly comparable, documented as such
- No test split evaluation — Cell 43 application runs on 5 sampled validation questions (demo only, not a rigorous evaluation)
- Historical baseline source files not available in Kaggle session (documented in comprehensive_rag_hybrid_report.json)
