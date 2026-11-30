# Notebook Implementation Map — ResearchGPT
## nlp-project-ffiinnaall.ipynb

**Total cells:** 45 (cells 0–43 executed; cell 44 empty/unexecuted)  
**Kernel:** Python 3 (Kaggle GPU, Python 3.13.15)  
**Execution:** Sequential, single session  

---

## Pipeline Overview

```
QASPER train split (888 papers)
     │
     ▼
[Cell 6] Corpus construction
  • Abstract chunks, text paragraph chunks, figure/table caption chunks
  • ~500 token max (word-based approx.), 10% overlap
  • Title + Section prefix prepended to each chunk
  • 54,388 total chunks
     │
     ▼
[Cell 8] Gold evidence mapping
  • Normalize and match annotator-supplied evidence to corpus chunks
  • 2,593 evaluation questions (2,240 with evidence, 271 unanswerable)
     │
     ├──────────────────┬─────────────────┐
     ▼                  ▼                 ▼
[Cell 12] BM25   [Cell 14] MiniLM   [Cell 16] MPNet
  888 paper-       384-dim            768-dim
  specific         L2-norm cosine     L2-norm cosine
  BM25Okapi        similarity         similarity
  indexes          paper-conditioned  paper-conditioned
     │                  │                 │
     └─────┬────────────┘         ┌───────┘
           ▼                      ▼
[Cell 18] RRF (k0=60)         [Cell 18] RRF (k0=60)
  BM25 + MiniLM                 BM25 + MPNet
  → rrf_bm25_minilm_rankings    → rrf_bm25_mpnet_rankings
           │                      │
           ▼                      ▼
[Cell 20] Cross-Encoder       [Cell 20] Cross-Encoder
  ms-marco-MiniLM-L-6-v2       ms-marco-MiniLM-L-6-v2
  reranks RRF candidates        reranks RRF candidates
  (candidate set preserved)     (candidate set preserved)
           │
           ▼ (MiniLM branch used for generation)
[Cell 22] Hybrid Context Selection + FLAN-T5 Generation
  • Candidate pool: top-20 from cross-encoder
  • MMR selection (λ=0.75): max 6 sources, 1000-token budget
  • google/flan-t5-base, max_new_tokens=128
  • 2,322 answers generated (271 DATASET_UNANSWERABLE skipped)
           │
           ▼
[Cell 28-31] NLI Verification
  • cross-encoder/nli-deberta-v3-base
  • Claim segmentation → hypothesis construction → evidence comparison
  • Full run: 2,322 questions, 2,476 claims
           │
           ▼
[Cell 33] Comparative Retrieval Evaluation (all 7 methods)
[Cell 37] Pipeline Validation (102 tests)
[Cell 39-40] Results, artifacts, visualizations
[Cell 41] ZIP export
[Cell 43] APPLICATION: 5-question validation-split demo
```

---

## Cell-by-Cell Technical Map

### Cell 0 — Markdown: Title and Introduction
**Purpose:** Project overview and motivation.  
**Key notes:**
- Notebook title: "Scientific QA with Retrieval-Augmented Generation"
- Research question asks about ColBERT reranking vs. hybrid retrieval
- Methods table lists: BM25, **SPECTER2** (dense), Hybrid RRF, **ColBERT Rerank**
- **CRITICAL:** Neither SPECTER2 nor ColBERT were implemented. These were the original intentions. The substitutions are MiniLM/MPNet and cross-encoder respectively.
- Pipeline diagram in cell accurately shows the chunking → BM25/dense → RRF → metrics flow (but labels SPECTER2 and ColBERT)
- Limitations mention: ColBERT depends on library (ragatouille), corpus limited by 12-hour session

### Cell 1 — Markdown: Section 2 header

### Cell 2 — Code (exec=1): Environment Setup and Configuration
**Purpose:** Define CONFIG, set seeds, detect GPU, record environment, save config.json and environment.json.  
**CONFIG key values:**
- `dataset_split`: "train"
- `seed`: 42
- `chunk_max_tokens`: 500
- `chunk_overlap_pct`: 0.1
- `bm25_top_k`: 100
- `dense_top_k`: 100
- `candidate_depth`: 100
- `eval_ks`: [1, 3, 5, 10]
- `primary_k`: 5
- `rrf_k0`: 60
- `dense_model`: "sentence-transformers/all-MiniLM-L6-v2"
- `dense_models`: ["sentence-transformers/all-MiniLM-L6-v2", "sentence-transformers/all-mpnet-base-v2"]
- `dense_adapter`: None
- `colbert_model`: "colbert-ir/colbertv2.0" (referenced in CONFIG but never instantiated)
- `smoke_test_papers`: None (overwritten after dataset load)
- `full_eval_questions`: None (overwritten after question build)
**Dependencies:** None (first code cell).  
**Output:** config.json, environment.json written to disk. Prints environment summary.  
**Execution status:** PASS (exec=1)

### Cell 3 — Markdown: Section 3 header

### Cell 4 — Code (exec=2): Dataset Loading
**Purpose:** Download QASPER train split parquet from HuggingFace and load via datasets library.  
**Implementation:** Direct HTTP GET to HuggingFace CDN at a pinned commit hash. Validates file size > 1 MB. Loads with `load_dataset("parquet", ...)`.  
**Output:** `qasper_dataset` with 888 records. Columns: id, title, abstract, full_text, qas.  
**Dependencies:** Cell 2 (CONFIG, IS_KAGGLE)  
**Execution status:** PASS (exec=2, 3 output items including progress display)

### Cell 5 — Markdown: Section 4 header

### Cell 6 — Code (exec=3): Corpus Construction and Chunking
**Purpose:** Build the 54,388-chunk corpus from all 888 QASPER training papers.  
**Key functions implemented:**
- `approx_token_count(text)`: `int(len(text.split()) * 1.3)` — word-based approximation, not exact tokenizer
- `split_large_text(text, max_tokens=500, overlap_pct=0.1)`: word-level splitting with stride = max_words - overlap_words; returns list of strings
- `build_corpus(dataset, max_papers, max_tokens, overlap_pct)`: iterates papers, adds abstract chunks (type="abstract"), text paragraph chunks (type="text"), figure/table caption chunks (type="figure" or "table")
**Chunk structure:** Each chunk has chunk_id, paper_id, title, section_name, chunk_type, position (per-paper counter), text (prefixed with "Title: X. Section: Y.\n"), original_text (unprefixed)  
**Chunk ID format:** `{paper_id}_{section_idx}_{para_idx}_{sub_idx}` for text; `{paper_id}_abstract_0` for abstract; `{paper_id}_float_{float_idx}_0` for figures/tables  
**Results:** 54,388 total chunks (abstract: 888, text: 46,943, figure: 2,926, table: 3,631)  
**Also builds:** `paper_to_chunks` dict mapping paper_id → list of corpus chunk indices  
**Also saves:** corpus_chunks.json, corpus_manifest.json  
**Dependencies:** Cell 4 (qasper_dataset)  
**Execution status:** PASS (exec=3)

### Cell 7 — Markdown: Section 5 header

### Cell 8 — Code (exec=4): Gold Evidence Mapping
**Purpose:** Build evaluation questions and map gold evidence paragraphs to corpus chunk indices.  
**Key design decisions:**
- Text normalization: lowercase, collapse whitespace
- Strip "Title: X. Section: Y.\n" prefix before matching chunk text
- FLOAT SELECTED: prefix handling — matches evidence to figure/table chunks
- Multiple annotators preserved; evidence aggregated across annotators per question
- yes_no answers: boolean → "yes"/"no" string
- `unanswerable` questions included with empty evidence sets
**build_eval_questions output structure per question:** question, paper_id, annotator_answers (list), reference_answers (list with text + type), is_unanswerable, gold_chunk_indices (set)  
**Result:** 2,593 questions total. `relevant_chunk_indices` = list of sets, one per question.  
**Evidence breakdown (from evidence_coverage.json):** 2,240 questions have ≥1 mapped gold chunk; 271 unanswerable; 100% mapping success for evidence-bearing questions.  
**Question answer type breakdown:** extractive=1321, free_form=615, yes_no=398, unanswerable=278  
**CONFIG updated:** `full_eval_questions=2593`, `smoke_test_papers=888`  
**Dependencies:** Cells 4, 6  
**Execution status:** PASS (exec=4)

### Cell 9 — Code (exec=5): Save Evaluation Snapshot
**Purpose:** Write evaluation_questions_snapshot.json (indices, question text, paper_id only; no evidence).  
**Dependencies:** Cell 8  
**Execution status:** PASS (exec=5)

### Cell 10 — Markdown: Section 6 header

### Cell 11 — Code (exec=6): Install Dependencies
**Purpose:** `%pip install -q rank-bm25 nltk`  
**Note:** environment.json captured before this cell ran; rank_bm25 "NOT INSTALLED" there is therefore not a problem.  
**Execution status:** PASS (exec=6)

### Cell 12 — Code (exec=7): BM25 Sparse Retrieval
**Purpose:** Build 888 paper-specific BM25Okapi indexes and retrieve candidates for all 2,593 questions.  
**Tokenization pipeline:**
1. Remove LaTeX artifacts: `INLINEFORM|BIBREF|TABREF|FIGREF|SECREF|EQREF|URLREF` (regex, case-insensitive)
2. NLTK `word_tokenize` (lowercase)
3. Remove English stopwords
4. Porter stemming
5. Keep only alpha tokens
**BM25 index:** One `BM25Okapi` object per paper, covering only that paper's chunks. Global indices preserved for later ranking.  
**Zero-score filtering:** Only chunks with positive BM25 score are returned (unlike vanilla BM25 which returns all).  
**bm25_search function:** Takes query, filter_paper_id (required), top_k. Returns list of dicts with chunk_idx, chunk_id, paper_id, score, rank, text, chunk_type, section_name.  
**Results saved:** bm25_rankings.pkl, bm25_metrics.pkl  
**Coverage:** 2,567/2,593 questions get results (retrieval_coverage=0.99 — 26 questions from papers where BM25 returns no positive-score chunks)  
**Key metrics (evidence-bearing, K=5):** R@5=0.4319, nDCG@5=0.3188, MRR@5=0.3187, avg 36.39 chunks per question  
**Dependencies:** Cells 4, 6, 8, 11  
**Execution status:** PASS (exec=7)

### Cell 13 — Markdown: Section 7 header

### Cell 14 — Code (exec=8): MiniLM Dense Retrieval
**Purpose:** Encode all 54,388 corpus chunks with all-MiniLM-L6-v2 and retrieve candidates paper-conditionally.  
**Model:** sentence-transformers/all-MiniLM-L6-v2; embedding dim=384; L2-normalized; batch_size=64; device=CUDA  
**Cache mechanism:** SHA-256 corpus fingerprint (chunk IDs + chunk text). If fingerprint matches, loads cached .npy embeddings. Cache version=2.  
**Retrieval:** For each question, retrieve paper's chunk indices, compute cosine similarity (dot product after L2 norm), sort descending, return top-100.  
**Results saved:** dense_embeddings_minilm.npy (54388×384), dense_embeddings_minilm_metadata.pkl, dense_rankings.pkl, dense_metrics.pkl  
**Key metrics (evidence-bearing, K=5):** R@5=0.4057, nDCG@5=0.3102, MRR@5=0.3149, avg 56.91 chunks/question  
**Coverage:** 2,593/2,593 (100%)  
**Dependencies:** Cells 4, 6, 8, 12  
**Execution status:** PASS (exec=8, multiple tqdm progress bars in outputs)

### Cell 15 — Markdown: Section 7B header

### Cell 16 — Code (exec=9): MPNet Dense Retrieval
**Purpose:** Same as Cell 14 but with all-mpnet-base-v2 (768-dim, batch_size=32).  
**Separate variable namespace:** mpnet_embeddings, mpnet_results, mpnet_model_info, mpnet_metrics  
**Cache uses same fingerprint logic as MiniLM.**  
**Results saved:** dense_embeddings_mpnet.npy (54388×768), dense_embeddings_mpnet_metadata.pkl, dense_rankings_all_mpnet_base_v2.pkl, dense_metrics_mpnet.pkl  
**Key metrics (evidence-bearing, K=5):** R@5=0.3194, nDCG@5=0.2386, MRR@5=0.2448  
**Coverage:** 2,593/2,593 (100%)  
**Note:** MPNet (768-dim, larger model) performs significantly worse than MiniLM (384-dim) on this task. Not explained in notebook.  
**Dependencies:** Cells 4, 6, 8, 12, 14  
**Execution status:** PASS (exec=9)

### Cell 17 — Markdown: Section 8 header (RRF formula documented)

### Cell 18 — Code (exec=10): Reciprocal Rank Fusion
**Purpose:** Fuse BM25 and dense rankings using RRF for both MiniLM and MPNet branches.  
**RRF formula:** `score(d) = Σ 1/(k0 + rank(d))` with k0=60, 1-based ranks, top-100 candidates  
**Tie-breaking:** Descending score, then ascending chunk_idx (deterministic)  
**Two experiments:**
1. BM25 + MiniLM → `rrf_minilm_results` → rrf_bm25_minilm_rankings.pkl
2. BM25 + MPNet → `rrf_mpnet_results` → rrf_bm25_mpnet_rankings.pkl
**Metrics saved:** rrf_metrics.pkl  
**Key metrics (evidence-bearing, K=5):** BM25+MiniLM: R@5=0.4786, nDCG@5=0.3699, MRR@5=0.3745; BM25+MPNet: R@5=0.4465, nDCG@5=0.343  
**Input validation:** Checks that retrieved chunks all belong to the correct paper (no cross-paper contamination)  
**Dependencies:** Cells 6, 8, 12, 14, 16  
**Execution status:** PASS (exec=10)

### Cell 19 — Markdown: Section 9 header (says "Optional ColBERT Reranking")

### Cell 20 — Code (exec=11): Cross-Encoder Reranking
**Purpose:** Rerank RRF candidates using a cross-encoder. Despite the Cell 19 heading saying "ColBERT", this implements a cross-encoder.  
**Model:** cross-encoder/ms-marco-MiniLM-L-6-v2; max_length=512; device=CUDA; batch_size=32  
**Critical design note:** The `cross_encoder_rerank` function preserves the exact candidate set (same chunks, new ordering). This is verified in Cell 21.  
**Two experiments:**
- Experiment A: rerank `rrf_minilm_results` → `cross_encoder_minilm_results` → reranked_bm25_minilm_rankings.pkl
- Experiment B: rerank `rrf_mpnet_results` → `cross_encoder_mpnet_results` → reranked_bm25_mpnet_rankings.pkl
**Smoke test:** Runs on question[0] to verify before full run  
**Cross-encoder score:** `cross_encoder_score` field added; `score` field overwritten with CE score; original RRF score lost  
**Sets:** `CROSS_ENCODER_AVAILABLE = True`  
**Dependencies:** Cells 6, 8, 18  
**Execution status:** PASS (exec=11)

### Cell 21 — Code (exec=12): Cross-Encoder Evaluation
**Purpose:** Compute retrieval metrics for both before (RRF) and after (CE) reranking.  
**Verifies candidate preservation:** Asserts set equality of chunk_idx before and after reranking.  
**Saves:** cross_encoder_retrieval_metrics.pkl  
**Key finding:** CE reranking significantly improves all metrics over RRF alone.  
**Dependencies:** Cells 8, 18, 20  
**Execution status:** PASS (exec=12)

### Cell 22 — Code (exec=13): Hybrid Context Selection + FLAN-T5 Generation
**Purpose:** The full generation pipeline.  
**Context selection algorithm:**
1. Take top-`REFINEMENT_CANDIDATE_K`=20 chunks from cross-encoder output
2. Greedy MMR (Maximal Marginal Relevance) selection: λ=0.75 (relevance weight), max 6 sources, 1000-token budget
3. Token counting uses NLTK word count approximation (same as chunk construction)
**Prompt format:** Context passages (each labeled with section + citation ID [C1], [C2]...) + question → FLAN-T5-base generates answer. max_new_tokens=128.  
**Citation generation:** System instructs FLAN-T5 to reference evidence with [Cx] IDs in its answer. Model rarely does so (59/2322 = 2.28%).  
**Unanswerable handling:** questions with `is_unanswerable=True` assigned status=DATASET_UNANSWERABLE, answer="I cannot answer this question based on the available evidence."  
**Checkpointing:** Every 25 questions → grounded_qa_minilm_hybrid_1000_checkpoint.json  
**Output:** grounded_qa_minilm_hybrid_1000.json (2,593 records: 2,322 GENERATED + 271 DATASET_UNANSWERABLE)  
**Runtime:** 1,214.2 seconds (~20 min), avg 0.468s/question  
**Dependencies:** Cells 4, 6, 8, 20  
**Execution status:** PASS (exec=13, some stderr warnings from transformers)

### Cell 23 — Code (exec=14): End-to-End Evaluation (Section 10B)
**Purpose:** Evaluate generated answers against QASPER references.  
**EM/F1 protocol:** Normalize answer (lowercase, remove articles, remove punctuation, remove citation markers [Cx]). Compute max EM across all references independently; compute max F1 across all references independently.  
**Citation validity check:** For each generated answer, extract [Cx] markers; check if Cx maps to a valid source in `selected_sources`.  
**Evidence coverage:** Check if any gold chunk index appears in selected_sources for that question.  
**Results saved:** answer_metrics_minilm_hybrid_1000.csv, end_to_end_question_metrics_minilm_hybrid_1000.csv, end_to_end_summary_minilm_hybrid_1000.json, citation_semantic_review_hybrid_1000.json (50-item sample for manual review)  
**Key metrics:** EM=0.0827, F1=0.1975, citation_presence_rate=0.0228, citation_validity=1.0 (all 173 valid), evidence_hit_rate=0.6741  
**Dependencies:** Cells 8, 22  
**Execution status:** PASS (exec=14)

### Cell 24 — Code (exec=15): Comprehensive RAG Report (Section 10C)
**Purpose:** Generate comprehensive_rag_hybrid_report.json and comprehensive_rag_hybrid_metrics.csv.  
**Historical baseline:** Records metrics for earlier 400-question run: EM=0.0655, F1=0.1802, citation_validity=0.7778, evidence_hit_rate=0.4023. Explicitly marked NOT_DIRECTLY_COMPARABLE (different question count, possibly different protocol). Original baseline files not available in session.  
**Protocol validation checks:** All pass except `baseline_and_hybrid_same_question_count`=false and `direct_baseline_comparison_performed`=false — both expected and correct.  
**Dependencies:** Cells 8, 22, 23  
**Execution status:** PASS (exec=15)

### Cell 25 — Code (exec=16): Display Hybrid Metrics CSV
**Purpose:** `pd.read_csv` + `display()` of comprehensive_rag_hybrid_metrics.csv.  
**Execution status:** PASS (exec=16)

### Cell 26 — Markdown: Implementation Coverage Table
**Purpose:** Documents the gap between originally planned and actually implemented components.  
**Table confirms:**
- SPECTER2 → MiniLM (Substituted)
- ColBERT → cross-encoder (Substituted)
- All other components: Implemented

### Cell 27 — Code (exec=17): Branch Comparison Diagnostic
**Purpose:** Validates all 7 retrieval result sets cover 2,593 questions; compares MiniLM vs MPNet branches at Dense, RRF, and CE stages; traces one question through all stages.  
**All 7 result sets validated (PASS).**  
**Dependencies:** Cells 8, 12, 14, 16, 18, 20  
**Execution status:** PASS (exec=17)

### Cell 28 — Code (exec=18): NLI Model Loading and Validation
**Purpose:** Load cross-encoder/nli-deberta-v3-base; validate generation output; set up claim segmentation and hypothesis construction.  
**NLI model:** CrossEncoder with 3 labels (entailment, contradiction, neutral). Label index identified from config.  
**Claim segmentation:** Split on sentence boundaries (`[.!?]\s+`).  
**Hypothesis construction:** `"The answer to '...' is [claim]."` or `"The method or explanation is [claim]."` (question-aware).  
**Support threshold:** 0.50 (entailment score must exceed 0.50 and exceed contradiction score).  
**Dependencies:** Cell 22  
**Execution status:** PASS (exec=18)

### Cell 29 — Code (exec=19): NLI Smoke Test (10 questions)
**Purpose:** Run full NLI pipeline on first 10 eligible generated answers.  
**Output:** grounded_qa_minilm_hybrid_1000_nli_smoke.json  
**IMPORTANT:** This is a smoke test only. Results from this cell must NOT be mixed with full NLI results from Cell 31.  
**Dependencies:** Cell 28  
**Execution status:** PASS (exec=19)

### Cell 30 — Code (exec=20): NLI Smoke Test Inspection
**Purpose:** Display detailed NLI decisions for the 10 smoke-test questions.  
**Dependencies:** Cell 29  
**Execution status:** PASS (exec=20)

### Cell 31 — Code (exec=21): Full NLI Verification (all 2,322 eligible questions)
**Purpose:** Run NLI verification on every generated answer (status=GENERATED with non-empty answer and non-empty selected_sources).  
**Eligibility check:** generation_status=="GENERATED" AND answer is non-empty AND selected_sources is non-empty.  
**Result stored in:** `full_nli_results` (list of 2,322 dicts)  
**Output:** grounded_qa_minilm_hybrid_1000_nli_full.json  
**Dependencies:** Cells 8, 22, 28  
**Execution status:** PASS (exec=21)

### Cell 32 — Code (exec=22): Final NLI Report
**Purpose:** Aggregate full_nli_results into claim-level and question-level CSVs plus summary JSON.  
**Outputs:** nli_claim_level_verification.csv, nli_question_level_verification.csv, nli_evidence_score_details.csv, nli_score_distribution.csv, nli_final_verification_report.json  
**Key aggregate:** 2,476 claims total; 997 SUPPORTED, 92 SUPPORTED_BY_COMBINED_EVIDENCE, 4 CONTRADICTED, 1383 INSUFFICIENT_EVIDENCE  
**Dependencies:** Cell 31  
**Execution status:** PASS (exec=22)

### Cell 33 — Code (exec=23): Comparative Retrieval Evaluation
**Purpose:** Evaluate all 7 retrieval methods on all 2,593 questions; produce comparison table.  
**Methods evaluated:** BM25, MiniLM Dense, MPNet Dense, BM25+MiniLM RRF, BM25+MPNet RRF, MiniLM RRF+CE, MPNet RRF+CE  
**Metrics computed:** Recall@K, Precision@K, nDCG@K, MRR (all questions and evidence-bearing subset), for K in [1,3,5,10]  
**Important design:** Uses variable lookup with fallback names; MPNet, RRF, CE variables found correctly.  
**Output:** retrieval_model_comparison.csv, retrieval_model_comparison_summary.json, retrieval_model_per_question_metrics.json  
**Dependencies:** Cells 8, 12, 14, 16, 18, 20  
**Execution status:** PASS (exec=23)

### Cells 34–36 — Markdown: Section headers (Retrieval Metrics, Experimental Protocol, Tests)

### Cell 37 — Code (exec=24): Pipeline Validation (Section 12)
**Purpose:** 102 automated tests covering all pipeline stages.  
**Results:** 95 PASS, 7 FAIL  
**Failures analysis:**
1. "All questions have question IDs" — FAIL: eval_questions dicts do not have a `question_id` field (minor; questions are indexed by position, paper_id is present)
2-7. MPNet embeddings, MPNet rankings, MiniLM RRF, MPNet RRF, MiniLM CE, MPNet CE — FAIL: variable lookup uses specific names (mpnet_embeddings, rrf_bm25_minilm_rankings, etc.) not found in globals at validation time. **The pkl files exist and the results were used correctly in earlier cells.** This is a variable naming / state issue at validation time, not missing data.  
**All generation, NLI, and corpus tests: PASS**  
**Dependencies:** All preceding cells  
**Execution status:** PASS (exec=24)

### Cell 38 — Markdown: Section 13 header

### Cell 39 — Code (exec=25): Results and Artifacts
**Purpose:** Regenerate and save retrieval_comparison.png (vertical bar chart), generation status CSV, final summary JSON, execution log.  
**Outputs:** retrieval_comparison.png, generation_results_summary.json, generation_status_distribution.csv, researchgpt_final_project_summary.json, execution_log.txt  
**Dependencies:** Cell 33, 22  
**Execution status:** PASS (exec=25)

### Cell 40 — Code (exec=26): Comparative Visualizations (Section 14)
**Purpose:** Generate additional plots. Uses retrieval_model_comparison.csv and nli_final_verification_report.json.  
**Outputs:** comparison_01_retrieval_performance.png (horizontal bar chart), comparison_05_nli_verification.png (NLI bar chart)  
**Note:** baseline_vs_hybrid_comparison.csv not found (not generated because baseline is not directly comparable); baseline plots skipped.  
**Dependencies:** Cells 33, 32  
**Execution status:** PASS (exec=26)

### Cell 41 — Code (exec=27): Export Artifacts
**Purpose:** ZIP all output files → scientific_qa_rag_full_train.zip; display download link.  
**Execution status:** PASS (exec=27)

### Cell 42 — Code (exec=30): Load Validation and Test Splits
**Purpose:** Load QASPER validation (281 papers) and test (416 papers) splits. Asserts lengths.  
**Note:** These are loaded but NOT used for full evaluation. Cell 43 uses validation split only for a 5-question demo.  
**Execution status:** PASS (exec=30)

### Cell 43 — Code (exec=31): Application — 7-Method Demo (5 Questions)
**Purpose:** Demonstrate the complete 7-method pipeline on 5 randomly sampled QASPER validation questions.  
**CRITICAL CLASSIFICATION: This is a demo/application, NOT a rigorous evaluation.**  
**What it does:** build_corpus(validation_split) → build_eval_questions → BM25 indexes → MiniLM/MPNet embeddings → RRF → CE reranking → per-question results displayed as tables.  
**This is NOT comparable to the main 2,593-question train-split experiment.**  
**The 5 questions are sampled; no aggregate metrics are computed.**  
**Execution status:** PASS (exec=31, extremely long output — 5 questions × 7 methods × many display tables)

### Cell 44 — Empty (unexecuted)

---

## Summary of what was NOT implemented

| Originally stated | What was actually done | Where documented |
|---|---|---|
| SPECTER2 dense embeddings | MiniLM (all-MiniLM-L6-v2) and MPNet (all-mpnet-base-v2) used instead | Cell 0 (mentions SPECTER2), Cell 26 (substitution table) |
| ColBERT v2 late-interaction reranking | cross-encoder/ms-marco-MiniLM-L-6-v2 used instead | Cell 19 markdown, Cell 20 code comment |
| Evaluation on validation/test splits | Only 5-question demo on validation split (Cell 43) | N/A |
| FAISS index | Not used; cosine similarity via numpy dot products | environment.json: faiss NOT INSTALLED |
| ragatouille (ColBERT library) | Not installed or imported | environment.json: ragatouille NOT INSTALLED |

---

## Data flow summary

| Stage | Input | Output | Cell |
|---|---|---|---|
| Dataset loading | HuggingFace CDN | qasper_dataset (888 papers) | 4 |
| Corpus construction | qasper_dataset | corpus_chunks (54,388), paper_to_chunks | 6 |
| Evidence mapping | corpus_chunks, qasper_dataset | eval_questions (2,593), relevant_chunk_indices | 8 |
| BM25 indexing | corpus_chunks, paper_to_chunks | bm25_indices (888 BM25Okapi objects) | 12 |
| BM25 retrieval | eval_questions, bm25_indices | bm25_results (dict, 2593 keys) | 12 |
| MiniLM embedding | corpus_chunks | dense_embeddings (54388×384) | 14 |
| MiniLM retrieval | eval_questions, dense_embeddings | dense_results (dict, 2593 keys) | 14 |
| MPNet embedding | corpus_chunks | mpnet_embeddings (54388×768) | 16 |
| MPNet retrieval | eval_questions, mpnet_embeddings | mpnet_results (dict, 2593 keys) | 16 |
| RRF (MiniLM) | bm25_results, dense_results | rrf_minilm_results (dict, 2593 keys) | 18 |
| RRF (MPNet) | bm25_results, mpnet_results | rrf_mpnet_results (dict, 2593 keys) | 18 |
| CE reranking (MiniLM) | rrf_minilm_results | cross_encoder_minilm_results (dict, 2593 keys) | 20 |
| CE reranking (MPNet) | rrf_mpnet_results | cross_encoder_mpnet_results (dict, 2593 keys) | 20 |
| Context selection + generation | cross_encoder_minilm_results, eval_questions | grounded_results (2593 records) | 22 |
| E2E evaluation | grounded_results, eval_questions | EM=0.0827, F1=0.1975 | 23 |
| NLI verification | grounded_results (eligible 2322) | full_nli_results (2322), 2476 claims | 31 |
| Comparative eval | all 7 result dicts | retrieval_model_comparison.csv | 33 |
