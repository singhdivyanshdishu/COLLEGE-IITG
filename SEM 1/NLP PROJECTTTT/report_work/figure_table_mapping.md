# Figure and Table Mapping — ResearchGPT Report

---

## Available Figures (Existing PNG Files)

### Figure A — Retrieval Model Performance Comparison (horizontal bar chart)
**File:** `scientific_qa_rag_full_train/comparison_01_retrieval_performance.png`  
**What it shows:** 3-panel horizontal bar chart. Left panel: Recall@5; Middle: nDCG@5; Right: MRR@5. All 7 retrieval methods plotted, ranked from best (MiniLM RRF+CE) at top to worst (MPNet Dense) at bottom.  
**Values shown on bars:** R@5: 0.5440/0.5436/0.4786/0.4465/0.4319/0.4057/0.3194; nDCG@5: 0.4239/0.4237/0.3699/0.3430/0.3188/0.3102/0.2386; MRR: 0.4209/0.4208/0.3745/0.3487/0.3187/0.3149/0.2448  
**Source data:** retrieval_model_comparison.csv  
**Evaluation subset:** Evidence-bearing questions (2,240)  
**Recommended section:** Section 10 (Results) or Section 6 (Retrieval Methods)  
**Suitable for report:** YES — clean, readable, shows all 7 methods with numeric labels  
**Caveat:** Labels say "MRR" (without "@5") — student should verify this is MRR@5 (confirmed from CSV column "MRR@5")

### Figure B — NLI-Based Claim Verification Distribution
**File:** `scientific_qa_rag_full_train/comparison_05_nli_verification.png`  
**What it shows:** Vertical bar chart with 3 bars: Supported=1089, Contradicted=4, Unsupported=1383. Title: "NLI-based Claim Verification Distribution."  
**Source data:** nli_final_verification_report.json  
**Recommended section:** Section 8 (Evidence, Citation, NLI) or Section 10 (Results)  
**Suitable for report:** YES — clear visualization of NLI outcomes  
**Caveat:** "Supported" includes both SUPPORTED (997) and SUPPORTED_BY_COMBINED_EVIDENCE (92). The figure correctly aggregates these. CONTRADICTED is barely visible at 4 (plot shows a very small bar). Caption must note that SUPPORTED_BY_COMBINED_EVIDENCE is included in the Supported bar.

### Figure C — Retrieval Model Performance Comparison (vertical bar chart)
**File:** `scientific_qa_rag_full_train/retrieval_comparison.png`  
**What it shows:** 3-panel vertical bar chart (same data as Figure A but different orientation). Methods on x-axis, scores on y-axis.  
**Source data:** retrieval_model_comparison.csv  
**Recommended section:** Same as Figure A  
**Suitable for report:** YES, but Figure A (horizontal) is more readable for 7 methods. Do not include both — choose one.  
**Note:** x-axis labels are at an angle; may be harder to read in print.

---

## Proposed Tables for Report

### Table 1 — Dataset Statistics
**Purpose:** Characterize the QASPER dataset and corpus.  
**Contents:**

| Item | Value |
|------|-------|
| Dataset | QASPER (allenai/qasper) |
| Split used | Train |
| Papers | 888 |
| Total corpus chunks | 54,388 |
| Chunk types | Abstract: 888; Text: 46,943; Figure: 2,926; Table: 3,631 |
| Max tokens per chunk (approx.) | 500 |
| Chunk overlap | 10% |
| Total evaluation questions | 2,593 |
| Evidence-bearing questions | 2,240 |
| Unanswerable questions | 271 |
| Answer types | Extractive: 1,321; Free-form: 615; Yes/No: 398; Unanswerable: 278 |

**Source:** corpus_manifest.json, evidence_coverage.json  
**Section:** Section 4 (Dataset) or Section 5 (Corpus Construction)

### Table 2 — System Configuration
**Purpose:** Document experimental hyperparameters.  
**Contents:**

| Component | Configuration |
|-----------|--------------|
| Sparse retrieval | BM25Okapi (rank-bm25), NLTK tokenizer, Porter stemmer, stop removal |
| Dense model 1 | all-MiniLM-L6-v2 (384-dim), L2-norm cosine similarity |
| Dense model 2 | all-mpnet-base-v2 (768-dim), L2-norm cosine similarity |
| Retrieval top-k | 100 candidates |
| RRF constant (k0) | 60 |
| Cross-encoder model | cross-encoder/ms-marco-MiniLM-L-6-v2, max_length=512 |
| Context budget | 1,000 tokens |
| Max selected sources | 6 |
| MMR lambda | 0.75 |
| Refinement candidate pool | Top-20 |
| Generation model | google/flan-t5-base |
| max_new_tokens | 128 |
| NLI model | cross-encoder/nli-deberta-v3-base |
| NLI support threshold | 0.50 |
| Evaluation K values | 1, 3, 5, 10 |
| Random seed | 42 |
| Platform | Kaggle GPU, Tesla T4 ×2 |

**Source:** config.json, Cell 2, Cell 14, Cell 16, Cell 20, Cell 22, Cell 28  
**Section:** Section 9 (Experimental Setup)

### Table 3 — Retrieval Model Comparison (Primary Table)
**Purpose:** Compare all 7 retrieval methods quantitatively.  
**Contents:**

| Method | R@1 | R@3 | R@5 | R@10 | nDCG@5 | MRR@5 |
|--------|-----|-----|-----|------|--------|-------|
| MiniLM RRF + Cross-Encoder | 0.2152 | 0.4273 | 0.544 | 0.7075 | 0.4239 | 0.4209 |
| MPNet RRF + Cross-Encoder | 0.2152 | 0.4268 | 0.5436 | 0.707 | 0.4237 | 0.4208 |
| BM25 + MiniLM RRF | 0.1831 | 0.3642 | 0.4786 | 0.6448 | 0.3699 | 0.3745 |
| BM25 + MPNet RRF | 0.1622 | 0.3338 | 0.4465 | 0.6168 | 0.343 | 0.3487 |
| BM25 | 0.1424 | 0.3158 | 0.4319 | 0.6053 | 0.3188 | 0.3187 |
| MiniLM Dense | 0.1499 | 0.3032 | 0.4057 | 0.5609 | 0.3102 | 0.3149 |
| MPNet Dense | 0.098 | 0.2272 | 0.3194 | 0.4906 | 0.2386 | 0.2448 |

**Source:** retrieval_model_comparison.csv  
**Note to student:** Add column header footnote: "Metrics computed on 2,240 evidence-bearing questions from QASPER train split."  
**Section:** Section 10 (Results)

### Table 4 — Generation and NLI Results
**Purpose:** Summarize end-to-end pipeline quality.  
**Contents:**

| Metric | Value | n |
|--------|-------|---|
| Exact Match (EM) | 0.0827 | 2,322 |
| Token F1 | 0.1975 | 2,322 |
| Evidence hit rate | 0.6741 | 2,240 |
| Mean evidence recall | 0.5638 | 2,240 |
| Citation presence rate | 0.0228 | 2,322 |
| Citation ID validity | 1.0 | 173 IDs |
| NLI: Supported claims | 1089/2476 (44.0%) | 2,322 |
| NLI: Contradicted claims | 4/2476 (0.16%) | 2,322 |
| NLI: Unsupported claims | 1383/2476 (55.9%) | 2,322 |
| Avg selected sources | 5.455 | 2,322 |
| Avg context tokens | 921.4 | 2,322 |

**Source:** end_to_end_summary_minilm_hybrid_1000.json, nli_final_verification_report.json  
**Section:** Section 8 and Section 10

### Table 5 — Evidence Coverage Breakdown
**Purpose:** Show what fraction of questions have gold evidence retrievable and in context.

| Stage | Questions | Evidence-bearing |
|-------|-----------|-----------------|
| Gold evidence in corpus | 2,240 | 100% (of 2,240) |
| Gold evidence retrieved (R@5) | ~1,219 | ~54.4% |
| Gold evidence in selected context | 1,510 | 67.4% |

**Note:** Row 2 (retrieved) is derived: 0.544 × 2240 ≈ 1219. This is approximate (recall is averaged over questions; not all have single-chunk gold evidence).  
**Source:** retrieval_model_comparison.csv (R@5), comprehensive_rag_hybrid_report.json (evidence_hit_rate)  
**Section:** Section 8 or Section 10

### Table 6 — Ablation: Cross-Encoder Reranking Gain
**Purpose:** Show the contribution of CE reranking over RRF.

| Branch | Stage | R@5 | nDCG@5 | MRR |
|--------|-------|-----|--------|-----|
| MiniLM | RRF (before CE) | 0.4786 | 0.3699 | 0.4086 |
| MiniLM | After CE | 0.5440 | 0.4239 | 0.4517 |
| MiniLM | Gain | +0.0654 | +0.0540 | +0.0431 |
| MPNet | RRF (before CE) | 0.4465 | 0.3430 | 0.3847 |
| MPNet | After CE | 0.5436 | 0.4237 | 0.4515 |
| MPNet | Gain | +0.0971 | +0.0807 | +0.0668 |

**Source:** cross_encoder_retrieval_metrics.pkl  
**Section:** Section 6 (Retrieval Methods) or Section 10

---

## System Architecture Diagram

**Can a system architecture diagram be accurately derived from the code?** YES, partially.

The pipeline is well-defined and consistently implemented. A diagram can show:
1. Input: QASPER paper + question
2. Corpus construction (abstract, text paragraphs, figure/table captions → 54,388 chunks with prefix)
3. Parallel retrieval: BM25 (sparse) and MiniLM/MPNet (dense)
4. RRF fusion (k0=60)
5. Cross-encoder reranking (top-100 candidates, ms-marco model)
6. MMR context selection (top-20 → ≤6 sources, 1000-token budget)
7. FLAN-T5-base generation with citation IDs
8. NLI verification (DeBERTa, claim level)

**What CANNOT be accurately shown:** SPECTER2 and ColBERT (not implemented). Do not draw them.  
**What must be labeled correctly:** "Cross-encoder reranking" NOT "ColBERT reranking"; "MiniLM/MPNet dense" NOT "SPECTER2."

**Recommendation:** Create this diagram from scratch based on the notebook implementation. Do not copy the Cell 0 diagram which shows SPECTER2 and ColBERT.

---

## Recommended Figure/Table Selection for Report

| # | Type | Content | Section |
|---|------|---------|---------|
| T1 | Table | Dataset statistics | §4 Dataset |
| T2 | Table | System configuration | §9 Experimental Setup |
| T3 | Table | Retrieval model comparison (7 methods) | §10 Results |
| T4 | Table | Generation + NLI results | §8 + §10 |
| T5 | Table | CE reranking ablation | §10 or §6 |
| F1 | Figure | comparison_01_retrieval_performance.png (horizontal) | §10 |
| F2 | Figure | comparison_05_nli_verification.png | §8 + §10 |
| F3 | Figure | System architecture diagram (to be drawn) | §3 or §7 |

Tables T5 and the detailed dataset breakdown (T1) could be merged if page space is tight.  
retrieval_comparison.png (vertical) is redundant with comparison_01 — use only one.
