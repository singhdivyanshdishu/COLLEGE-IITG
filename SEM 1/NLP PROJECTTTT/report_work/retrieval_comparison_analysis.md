# Retrieval Comparison Analysis — ResearchGPT

**All metrics on QASPER train split (888 papers, 54,388 chunks, 2,593 questions, 2,240 evidence-bearing).**  
**Sources: retrieval_model_comparison.csv, retrieval_model_comparison_summary.json, cross_encoder_retrieval_metrics.pkl, rrf_metrics.pkl, dense_metrics.pkl, dense_metrics_mpnet.pkl, bm25_metrics.pkl**

---

## 1. Overview of the 7 Methods

| # | Method | Type | Model(s) |
|---|--------|------|---------|
| 1 | BM25 | Sparse / lexical | BM25Okapi (rank-bm25) + NLTK tokenizer + Porter stemmer |
| 2 | MiniLM Dense | Dense / semantic | sentence-transformers/all-MiniLM-L6-v2 (384-dim) |
| 3 | MPNet Dense | Dense / semantic | sentence-transformers/all-mpnet-base-v2 (768-dim) |
| 4 | BM25 + MiniLM RRF | Hybrid sparse+dense | RRF k0=60 fusion of BM25 and MiniLM |
| 5 | BM25 + MPNet RRF | Hybrid sparse+dense | RRF k0=60 fusion of BM25 and MPNet |
| 6 | MiniLM RRF + CE | Hybrid + reranking | RRF (BM25+MiniLM) reranked by cross-encoder |
| 7 | MPNet RRF + CE | Hybrid + reranking | RRF (BM25+MPNet) reranked by cross-encoder |

**Common design:** All methods use paper-conditioned retrieval — each question is answered only within the corpus chunks belonging to that question's paper. This is architecturally important and differs from open-corpus retrieval.

---

## 2. Method Implementations

### 2.1 BM25 (Cell 12)

**Algorithm:** BM25Okapi from rank-bm25 library. Standard Okapi BM25 scoring function.  
**Preprocessing:** LaTeX artifact removal (INLINEFORM, BIBREF, etc.) → lowercase → NLTK word_tokenize → English stopword removal → Porter stemming. Same preprocessing for documents and queries.  
**Index structure:** One BM25Okapi object per paper (888 indexes total). Paper's chunks are the documents. Global chunk indices preserved for cross-referencing.  
**Zero-score filtering:** Chunks with score=0 are excluded from results. This is why BM25 returns only 36.4 chunks on average vs 56.9 for dense methods (which return top-k regardless of score).  
**Top-k:** 100 candidates requested; fewer returned when fewer positive-score chunks exist.

**Coverage issue:** 26/2,593 questions (1%) return no results. These are questions from papers whose content produces no positive BM25 scores for that specific query (possibly very short papers or queries with no vocabulary overlap after stemming).

### 2.2 MiniLM Dense Retrieval (Cell 14)

**Model:** sentence-transformers/all-MiniLM-L6-v2. A lightweight BERT-variant distilled for semantic similarity. 384 dimensions, 6 layers, 22M parameters.  
**Encoding:** All 54,388 corpus chunks encoded offline in batch_size=64. Results cached to .npy file with SHA-256 corpus fingerprint.  
**Retrieval:** For query q, encode q using same model; compute cosine similarity against paper's chunk embeddings (dot product after L2 normalization); rank descending; return top-100.  
**L2 normalization:** Applied to both chunk and query embeddings. Cosine similarity = dot product for L2-normalized vectors.  
**Full corpus coverage:** 2,593/2,593 (1.00) — dense retrieval always returns exactly top-k candidates.

### 2.3 MPNet Dense Retrieval (Cell 16)

**Model:** sentence-transformers/all-mpnet-base-v2. Larger than MiniLM — 768 dimensions, 12 layers, 110M parameters. The "mpnet-base" architecture modifies masked prediction.  
**Batch size:** 32 (smaller than MiniLM due to larger model size).  
**Same retrieval logic as MiniLM** — L2-normalized cosine similarity, paper-conditioned, top-100.  
**Performance:** Substantially worse than MiniLM on this task (R@5: 0.3194 vs 0.4057). This is counter-intuitive given MPNet's larger capacity. Possible explanations: (1) all-MiniLM-L6-v2 was specifically optimized for sentence similarity tasks; (2) word-based chunk construction may not suit MPNet's pooling strategy; (3) scientific domain specificity. The notebook does not analyze this discrepancy.

### 2.4 BM25 + MiniLM RRF (Cell 18)

**Fusion algorithm:** Reciprocal Rank Fusion (Cormack et al., 2009).  
**Formula:** score(d) = Σ_r 1/(k0 + rank_r(d)), where k0=60, ranks are 1-based, summed over BM25 and MiniLM rankings.  
**Tie-breaking:** Descending RRF score; ascending chunk_idx for ties (deterministic).  
**Candidate union:** All chunks that appear in either BM25 or MiniLM results are eligible. Returns top-100 by RRF score.  
**k0=60:** Standard value from the original RRF paper. Higher k0 reduces the influence of top-ranked documents; lower k0 amplifies the reward for top positions.

### 2.5 BM25 + MPNet RRF (Cell 18)

**Same as above** but fuses BM25 with MPNet rankings instead of MiniLM. All hyperparameters identical.

### 2.6 MiniLM RRF + Cross-Encoder (Cells 20-21)

**Reranker:** cross-encoder/ms-marco-MiniLM-L-6-v2. A cross-encoder takes (query, passage) concatenated as input and outputs a relevance score. Trained on MS MARCO.  
**max_length:** 512 tokens.  
**Input:** Top-100 candidates from BM25+MiniLM RRF.  
**Output:** Same 100 candidates, re-sorted by cross-encoder score. Candidate set is NOT changed.  
**Verification (Cell 21):** `validate_candidate_preservation` checks `set(before_chunk_ids) == set(after_chunk_ids)` for every question. All pass.  
**Note:** The cross-encoder is NOT ColBERT. ColBERT uses late interaction (MaxSim). The cross-encoder uses full cross-attention between query and passage (more expensive but different from MaxSim).

### 2.7 MPNet RRF + Cross-Encoder (Cells 20-21)

**Same cross-encoder** applied to BM25+MPNet RRF candidates. Identical reranker model and configuration.

---

## 3. Comparative Performance Analysis

### 3.1 Ranking by nDCG@5 (evidence-bearing subset)

| Rank | Method | R@5 | nDCG@5 | MRR@5 |
|------|--------|-----|--------|-------|
| 1 | MiniLM RRF + CE | 0.5440 | 0.4239 | 0.4209 |
| 2 | MPNet RRF + CE | 0.5436 | 0.4237 | 0.4208 |
| 3 | BM25 + MiniLM RRF | 0.4786 | 0.3699 | 0.3745 |
| 4 | BM25 + MPNet RRF | 0.4465 | 0.3430 | 0.3487 |
| 5 | BM25 | 0.4319 | 0.3188 | 0.3187 |
| 6 | MiniLM Dense | 0.4057 | 0.3102 | 0.3149 |
| 7 | MPNet Dense | 0.3194 | 0.2386 | 0.2448 |

### 3.2 Sparse vs Dense: BM25 outperforms MiniLM Dense and MPNet Dense

On this paper-conditioned scientific QA task:
- BM25 R@5=0.4319 > MiniLM Dense R@5=0.4057 (BM25 is better by 0.0262)
- BM25 nDCG@5=0.3188 > MiniLM Dense nDCG@5=0.3102 (BM25 is better by 0.0086)

**Observation:** BM25 outperforms both dense models. This is consistent with literature showing BM25 remains strong for domain-specific scientific text where exact keyword matching (e.g., model names, dataset names, specific values) matters. The QASPER answers are often specific factual terms that appear verbatim in the evidence.

**Caveat:** BM25 has coverage 0.99 vs 1.00 for dense. Comparing on the same 2,567 questions with BM25 results vs all 2,593 for dense is a slight disadvantage for BM25.

**MPNet substantially underperforms MiniLM:** MPNet Dense R@5=0.3194 vs MiniLM Dense R@5=0.4057 — a gap of 0.0863. MPNet is a larger model trained similarly. This gap is not explained in the notebook and should be investigated.

### 3.3 Hybrid Fusion: RRF improves over individual components

Comparing BM25 alone, MiniLM alone, and their fusion:
- BM25 R@5=0.4319; MiniLM R@5=0.4057; BM25+MiniLM RRF R@5=0.4786
- The RRF fusion (+0.0467 over BM25 alone, +0.0729 over MiniLM alone) outperforms both individual methods

**Why RRF works:** The two ranking systems make complementary errors. BM25 rewards exact lexical overlap; MiniLM rewards semantic similarity. Evidence chunks relevant in one but not the other get promoted by the union. The 1/(k0+rank) formula ensures that a chunk ranked moderately well by both systems scores higher than a chunk ranked first by only one.

**MPNet RRF underperforms MiniLM RRF:** BM25+MiniLM RRF (0.4786) > BM25+MPNet RRF (0.4465). Since MPNet Dense is weaker, it contributes less complementary signal to the BM25 rankings in the fusion.

### 3.4 Cross-Encoder Reranking: Substantial improvement over RRF

| Stage | MiniLM branch R@5 | Gain |
|-------|------------------|------|
| BM25+MiniLM RRF | 0.4786 | — |
| MiniLM RRF + CE | 0.5440 | +0.0654 (+13.7%) |

| Stage | MPNet branch R@5 | Gain |
|-------|-----------------|------|
| BM25+MPNet RRF | 0.4465 | — |
| MPNet RRF + CE | 0.5436 | +0.0971 (+21.7%) |

**Observation:** CE reranking adds substantial gains on top of RRF. The cross-encoder can model fine-grained query-document interaction that neither BM25 nor cosine similarity captures.

**MPNet branch gains more from CE:** This is consistent with the weaker MPNet RRF baseline leaving more room for improvement. After CE reranking, both branches converge to nearly identical performance (R@5: 0.5440 vs 0.5436, nDCG@5: 0.4239 vs 0.4237), suggesting the cross-encoder dominates the final ranking regardless of which dense model was used upstream.

### 3.5 nDCG@5 and MRR@5 trends

nDCG@5 measures ranking quality weighted by position. MRR@5 rewards placing the first relevant chunk as high as possible. Both metrics follow the same ordering as R@5, confirming that the ranking improvements are genuine (not just recall gains at low precision).

**R@1 reveals early-precision differences:**
- CE methods: R@1=0.2152 (highest)
- BM25+MiniLM RRF: R@1=0.1831
- MiniLM Dense: R@1=0.1499
- MPNet Dense: R@1=0.0980

The CE's ability to place a gold chunk at rank 1 is significantly better than any other method — more than double MPNet Dense.

### 3.6 Recall at higher cutoffs

At K=10:
- MiniLM RRF + CE: R@10=0.7075 — 70.75% of gold evidence found in top 10
- BM25: R@10=0.6053
- MiniLM Dense: R@10=0.5609
- MPNet Dense: R@10=0.4906

The recall ceiling at K=10 is bounded by corpus construction — some gold evidence may not have been chunked into a chunk that closely matches the gold text (due to the word-based chunking, overlap imprecision, or FLOAT SELECTED captions not matching exactly).

---

## 4. Computational Cost and Practical Considerations

| Method | Embedding | Index build | Query time | GPU required |
|--------|-----------|-------------|------------|--------------|
| BM25 | None | Fast (CPU, ~minutes) | Very fast (CPU) | No |
| MiniLM Dense | 54388 chunks × 384-dim | ~minutes on GPU | Fast (matmul) | Recommended |
| MPNet Dense | 54388 chunks × 768-dim | ~minutes on GPU | Fast (matmul) | Recommended |
| BM25 + MiniLM RRF | Same as above | Negligible | Negligible (list merge) | No extra |
| BM25 + MPNet RRF | Same as above | Negligible | Negligible | No extra |
| MiniLM/MPNet + CE | Same as above | None (reranks existing) | 2593 × 100 pairs scored | Required (heavy) |

**CE reranking is the most expensive retrieval stage.** Each query requires scoring 100 (query, chunk) pairs through a BERT-base cross-encoder. The notebook does not record retrieval latency for CE individually, but the generation took ~20 min total including retrieval.

**Embeddings are cached:** The fingerprint-based caching means re-running the notebook with the same corpus does not require re-encoding. The .npy files are 80 MB (MiniLM) and 159 MB (MPNet).

---

## 5. Key Observations (Observations Only — No Causal Claims)

1. **Cross-encoder reranking provides the largest single improvement** in this experiment — approximately +13-22% R@5 over the RRF stage.
2. **RRF fusion outperforms both individual components** (BM25 and dense), consistent with the general finding in IR literature.
3. **BM25 outperforms MiniLM Dense** on this task. This is not universal but is consistent with tasks where exact lexical matching matters.
4. **MPNet Dense performs notably worse than MiniLM Dense** despite being a larger model. The reason is not investigated in the notebook.
5. **After CE reranking, MiniLM and MPNet branches converge** to nearly identical performance, suggesting the CE dominates.
6. **Coverage and candidate depth matter for CE:** The CE only sees the 100 candidates from RRF. Any gold chunk outside the top-100 cannot be recovered.

---

## 6. Limitations of This Retrieval Comparison

- All evaluations are on the QASPER train split — retrieval models were not evaluated on held-out data. However, retrieval models were not trained on this data (only inference); overfitting risk is low for BM25 and sentence-transformers. The CE reranker (ms-marco-MiniLM-L-6-v2) was also not fine-tuned on QASPER.
- Paper-conditioned retrieval assumes the paper of origin is known at query time. This is appropriate for QASPER but not for open-domain scientific QA.
- Gold evidence matching uses normalized text overlap. If a gold evidence paragraph was split across chunks, or the chunking does not cover the exact text, the gold evidence cannot be matched and recall is underestimated.
- No statistical significance testing was performed. Small differences between methods (e.g., MiniLM vs MPNet CE: 0.5440 vs 0.5436) may not be meaningful.
- Retrieval quality improvements do not guarantee generation quality improvements (see generation_and_nli_analysis.md).
