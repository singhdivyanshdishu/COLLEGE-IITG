# ACL 2023 Report Structure and Page Plan — ResearchGPT

**Submission requirement:** 10–12 pages in ACL 2023 format  
**Template source:** deliverables_reference/acl2023.docx  
**Page limit policy:** 8 pages standard (ACL long paper limit), but instructor requires 10–12 pages. Follow the instructor's requirement while using ACL 2023 formatting. Limitations section does NOT count toward the page limit.

---

## ACL 2023 Formatting Specifications (from acl2023.docx)

| Element | Specification |
|---------|--------------|
| Font family | Times (preferred); Times New Roman or Computer Modern acceptable |
| Paper title | 15 pt, bold |
| Author names | 12 pt, bold |
| Author affiliation | 12 pt |
| The word "Abstract" | 12 pt, bold |
| Abstract text | 10 pt |
| Section titles | 12 pt, bold |
| Body text | 11 pt |
| Captions | 10 pt |
| Bibliography | 10 pt |
| Footnotes | 9 pt |
| Page size | A4 |
| Margins | 0.98 in (all sides) |
| Line spacing | Multiple, 1.05 pt |
| Justification | Justified (Ctrl+J in Word) |
| Font kerning | 0.1 pt condensed |
| Column layout | Two-column (standard ACL) |
| Hyperlinks | Dark Blue, Color Hex #000099 |
| Limitations | Mandatory; after Conclusion, before References; NOT counted in page limit |
| Ethics Statement | After Conclusion, before References; NOT counted in page limit |
| Appendices | Directly follow text and references (lettered A, B, C...) |
| URLs | 10 pt Courier New, no underline, formatted as Hyperlinks |
| Figures/Tables | Insert as Text Box; Caption style "ACL Caption" (10 pt) |
| Equation numbering | Right-aligned; update with Ctrl-A + F9 |

**Critical formatting notes:**
- Remove header, footer, and line numbering for final version (keep during review)
- The ACL template itself conforms to its own specifications — use it as the formatting reference
- All Styles available in the acl2023.docx template; expand Styles tile in Word Home tab

---

## Section-by-Section Report Plan

### Abstract (~200 words, ~0.1 page)
**Purpose:** Summarize the problem, approach, main results, and key finding.  
**Must cover:**
- Scientific QA is the task
- QASPER dataset, RAG pipeline
- 7 retrieval methods compared
- Best result: R@5=0.544 (MiniLM RRF + CE)
- Generation: EM=0.083, F1=0.197
- NLI: 44% claim support rate
- Key finding: RRF fusion + CE reranking outperforms individual components

**Student must write:** In your own words. Do not copy any provided descriptions.

---

### 1. Introduction (~0.7 pages)
**Purpose:** Motivate scientific QA and RAG; state the research question; preview contributions.  
**Topics to cover:**
- Scientific papers are long, dense, domain-specific
- Retrieval bottleneck: generation quality bounded by retrieval quality
- Research questions: Does hybrid retrieval outperform individual methods? Does CE reranking add further gains?
- Contributions: 7-method comparison on QASPER, full-pipeline evaluation (EM, F1, NLI, citations)

**Key notebook/file references:** Cell 0 (motivation), Cell 2 (CONFIG), Cell 26 (implementation coverage)  
**Student must address:** Why is retrieval quality important for scientific QA specifically? What is the gap this project fills?

---

### 2. Task Definition and Problem Formulation (~0.3 pages)
**Purpose:** Formally define the scientific QA task.  
**Topics:**
- Input: scientific paper + question
- Output: grounded natural-language answer
- Paper-conditioned retrieval (not open-domain)
- Evidence grounding: gold evidence paragraphs provide ground truth for retrieval evaluation
- Evaluation dimensions: retrieval quality, answer quality, citation validity, NLI grounding

**Key references:** Cell 0 (research question), Cell 8 (question types: extractive, free-form, yes/no, unanswerable)

---

### 3. Dataset (~0.5 pages)
**Purpose:** Describe QASPER precisely with exact statistics.  
**Topics:**
- QASPER (Dasigi et al., 2021) — scientific QA over NLP papers
- Structure: paper title, abstract, full_text (sections × paragraphs), QA pairs with gold evidence
- Split used: TRAIN (888 papers) — explain why train split was used (full Kaggle session, 12-hour limit)
- 54,388 corpus chunks; 2,593 evaluation questions; 2,240 evidence-bearing; 271 unanswerable
- Answer types: extractive (1,321), free-form (615), yes/no (398), unanswerable (278)
- Multiple annotators per question (mostly 1, some 2); evidence aggregated across annotators

**Table to include:** Table 1 (Dataset Statistics)  
**Key references:** Cell 4, Cell 8, corpus_manifest.json, evidence_coverage.json  
**Student must address:** Why was the train split used? What are the implications for evaluation?

---

### 4. Corpus Construction and Preprocessing (~0.7 pages)
**Purpose:** Describe how the corpus was built from raw papers.  
**Topics:**
- Chunk types: abstract, text paragraphs, figure/table captions
- Title + Section prefix added to every chunk (why: provides context for retrieval queries)
- Token approximation: word_count × 1.3 (explain the limitation)
- max_tokens=500 with 10% overlap: word-level splitting, stride = max_words - overlap_words
- LaTeX artifact removal in BM25 tokenization (INLINEFORM, BIBREF, TABREF, etc.)
- Chunk ID structure: enables paper-conditioned retrieval
- 888 papers × ~61 chunks avg = 54,388 total

**Key references:** Cells 6, 12 (tokenizer). corpus_manifest.json for chunk type counts.  
**Student must address:** What are the tradeoffs of word-based vs. tokenizer-based chunking? Does the 10% overlap help or hurt?

---

### 5. Retrieval Methods (~1.5 pages)

#### 5.1 BM25 Sparse Retrieval
**Topics:**
- BM25Okapi algorithm (formula, meaning of k1, b — standard values in rank-bm25)
- Paper-conditioned retrieval (one BM25 index per paper)
- Preprocessing: NLTK tokenization, stopword removal, Porter stemming, LaTeX cleanup
- Zero-score filtering (only positive-score chunks returned)
- 888 paper-specific indexes; avg 36.4 candidates returned

#### 5.2 Dense Retrieval with Sentence Transformers
**Topics:**
- Sentence embedding models: all-MiniLM-L6-v2 (384-dim) and all-mpnet-base-v2 (768-dim)
- L2-normalized cosine similarity; paper-conditioned top-100
- Fingerprint-based embedding cache
- Distinction from SPECTER2 (which was originally planned but not implemented)
- Note: both models retrieve 56.9 candidates on average (full top-k always returned)

#### 5.3 Reciprocal Rank Fusion (RRF)
**Topics:**
- RRF formula: score(d) = Σ 1/(k0 + rank(d)); k0=60; 1-based ranks
- Why RRF: combines complementary signals from lexical and semantic retrieval
- Two configurations: BM25+MiniLM and BM25+MPNet

#### 5.4 Cross-Encoder Reranking
**Topics:**
- Cross-encoder architecture: full cross-attention (query, passage) pairs
- Model: cross-encoder/ms-marco-MiniLM-L-6-v2 (NOT ColBERT — be explicit)
- Input: top-100 RRF candidates; output: same 100 re-ranked by CE score
- Candidate set preserved exactly (validated in Cell 21)

**Table to include:** Table 3 (Retrieval Model Comparison)  
**Table to include:** Table 6 (CE Reranking Ablation)  
**Figure to include:** Figure A (Retrieval Performance Comparison)  
**Key references:** Cells 12, 14, 16, 18, 20, 21

---

### 6. Context Selection and Answer Generation (~0.8 pages)

#### 6.1 Hybrid Context Selection (MMR)
**Topics:**
- Candidate pool: top-20 from cross-encoder
- Greedy MMR with λ=0.75: balances relevance and diversity
- Token budget: 1,000; max 6 sources
- Average context: 5.455 sources, 921 tokens

#### 6.2 Answer Generation with FLAN-T5
**Topics:**
- Generator: google/flan-t5-base (~250M parameters, encoder-decoder)
- Prompt: evidence passages labeled [C1]...[C6] + question
- max_new_tokens=128
- Citation generation instruction: model rarely complies (2.28% citation presence)
- Unanswerable handling: dataset-labelled questions get fixed abstention string

**Table to include:** Generation rows from Table 4 (EM=0.0827, F1=0.1975, avg 5.455 sources, avg 921 tokens)  
**Key references:** Cells 22, 23

---

### 7. Evidence, Citation Validation, and NLI Verification (~1.0 pages)

#### 7.1 Evidence Coverage
**Topics:**
- Gold chunk hit rate in selected context: 67.41% (1,510/2,240 questions)
- Mean evidence recall: 56.38%
- Relationship between retrieval quality and context quality

#### 7.2 Citation Generation and Validity
**Topics:**
- Only 59/2,322 answers contain citation markers (2.28% presence rate)
- All 173 cited IDs resolve to valid sources (100% structural validity)
- Semantic support requires NLI (not automatically verified for citations specifically)

#### 7.3 NLI-Based Answer Grounding
**Topics:**
- NLI model: cross-encoder/nli-deberta-v3-base (DeBERTa v3, 3 classes)
- Claim extraction from generated answer (sentence splitting)
- Hypothesis construction: "The answer to '...' is [claim]."
- Two-stage: individual passage entailment → combined passage if no single support
- Results: 44.0% supported (997 individual + 92 combined), 0.16% contradicted, 55.9% insufficient evidence
- Median entailment score even for best evidence is low (0.074) — most pairs are neutral

**Figure to include:** Figure B (NLI Verification Distribution)  
**Table to include:** NLI rows from Table 4  
**Key references:** Cells 28, 31, 32, nli_final_verification_report.json

---

### 8. Experimental Setup (~0.4 pages)
**Purpose:** Document all hyperparameters and hardware.  
**Topics:**
- QASPER train split only (888 papers, 2,593 questions) — explain that no held-out test evaluation was done
- Evaluation protocol: R@K (K∈{1,3,5,10}), nDCG@K, MRR@K — evidence-bearing subset
- Answer quality: max EM / max F1 across references (computed independently)
- Hardware: Kaggle GPU, 2× Tesla T4, Python 3.13, CUDA 12.8, ~12-hour session

**Table to include:** Table 2 (System Configuration)  
**Key references:** config.json, environment.json, Cell 2

---

### 9. Results and Quantitative Analysis (~1.5 pages)

#### 9.1 Retrieval Results
- Present Table 3 and Figure A
- Rank ordering and key comparisons: CE > RRF > BM25 alone ≈ MiniLM Dense
- BM25 vs MiniLM Dense: BM25 wins (R@5 0.4319 vs 0.4057) — unexpected for general NLP but consistent with scientific QA
- MPNet underperforms MiniLM despite larger size (R@5 0.3194 vs 0.4057) — unexplained

#### 9.2 RRF Fusion Analysis
- BM25+MiniLM RRF (0.4786) > BM25 (0.4319) and MiniLM (0.4057) individually
- Confirms complementary signal hypothesis

#### 9.3 Cross-Encoder Reranking
- Table 6: substantial gains (+13.7% MiniLM, +21.7% MPNet at R@5)
- After CE, both branches converge (0.5440 vs 0.5436) — CE dominates final ranking

#### 9.4 Generation Quality
- EM=0.0827, F1=0.1975 — low but expected for FLAN-T5-base on complex scientific QA
- Cannot compare to baseline (different question sets)

#### 9.5 NLI Verification
- 44% claim support rate; near-zero contradiction (0.16%)
- 55.9% insufficient evidence — model generates claims not grounded in retrieved context

---

### 10. Discussion and Error Analysis (~1.0 pages)

#### 10.1 Does better retrieval → better generation?
- No controlled experiment — only one retrieval method used for generation
- Correlation cannot be established from this experiment

#### 10.2 Why does BM25 outperform dense models?
- Scientific QA often requires exact factual matches (model names, dataset names, specific values)
- Lexical matching suits these queries; semantic embedding may oversmooth

#### 10.3 Why does MPNet underperform MiniLM?
- Not investigated in the notebook
- Student should propose hypotheses (training distribution, pooling strategy) and acknowledge uncertainty

#### 10.4 Error analysis of generation failures
- Yes/no questions: model generates verbose answers instead of "yes"/"no"
- Numeric answers (e.g., "2,714"): sometimes correct (EM=1.0 for q23), often paraphrased
- Long extractive answers: high F1 partial credit but rarely exact match

#### 10.5 NLI analysis
- Short answers ("positive and negative") may not form strong NLI hypotheses
- 55.9% insufficient evidence may reflect template mismatch or retrieved context not containing the answer

---

### 11. System Architecture / Interactive Application (~0.5 pages)

**Purpose:** Describe Cell 43 — the 5-question validation-split application demo.  
**Topics:**
- Complete 7-method pipeline built fresh on validation split (281 papers)
- 5 randomly sampled questions from validation split (seed=42)
- Per-question display of retrieval results, RRF fusion, CE reranking
- CLASSIFICATION: demo application, not a rigorous evaluation
- Validates that the system can generalize to unseen papers (281 validation papers)

**Key reference:** Cell 43  
**Student must address:** What does this demo show? What are its limitations?

---

### 12. Limitations (mandatory, does not count toward page limit)
**Required by ACL 2023. Must be specific and technical.**

Suggested limitations to discuss:
1. All evaluation on train split — retrieval and generation models not evaluated on held-out test set
2. FLAN-T5-base is a small model; larger models (GPT-4, LLaMA-3, etc.) would likely achieve much higher EM/F1
3. Originally planned SPECTER2 and ColBERT substituted with general-purpose alternatives
4. Word-based token approximation (×1.3) used instead of actual tokenizer count
5. Paper-conditioned retrieval assumes paper identity known at query time
6. No statistical significance testing
7. Gold evidence matching uses text overlap; chunking may split gold evidence across chunk boundaries
8. Citation generation rate is very low (2.28%); citation grounding not fully verified
9. Historical baseline (400q) not directly comparable to full experiment (2,593q)
10. NLI threshold of 0.50 is not tuned; different thresholds may yield different support rates

---

### References
- Dasigi et al. (2021) — QASPER paper (NAACL)
- Cormack et al. (2009) — Reciprocal Rank Fusion
- Robertson & Zaragoza (2009) — BM25
- Wang et al. (2020) — MiniLM / Sentence Transformers
- Reimers & Gurevych (2019) — Sentence-BERT
- Raffel et al. (2020) — T5 / FLAN-T5
- He et al. (2021) — DeBERTa
- Relevant ACL/EMNLP papers on RAG (e.g., Lewis et al., 2020 — RAG)

---

## Page Budget Estimate (10–12 pages)

| Section | Estimated pages |
|---------|----------------|
| Abstract | 0.1 |
| 1. Introduction | 0.7 |
| 2. Task Definition | 0.3 |
| 3. Dataset | 0.5 |
| 4. Corpus Construction | 0.7 |
| 5. Retrieval Methods | 1.5 |
| 6. Context Selection + Generation | 0.8 |
| 7. Evidence, Citation, NLI | 1.0 |
| 8. Experimental Setup | 0.4 |
| 9. Results | 1.5 |
| 10. Discussion | 1.0 |
| 11. System / Application | 0.5 |
| Tables (T1–T6) | ~1.0 |
| Figures (F1–F3) | ~1.0 |
| **Total** | **~11.0** |
| 12. Limitations (excluded from count) | ~0.5 |
| References | ~0.5–1.0 |

This puts the report at approximately 11 pages of content, comfortably in the 10–12 range.

---

## Notes on Compliance with Academic Policy

The instructor's policy prohibits AI from writing, completing, or revising the assignment. This document is a planning and analysis resource, not a drafted report. Each section identifies what the student must write in their own words, which technical facts must be accurate, and what questions must be answered based on the student's own understanding.
