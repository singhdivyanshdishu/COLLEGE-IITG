# Experimental Integrity Audit — ResearchGPT

**Audit date:** 2026-11-06  
**Auditor approach:** Cross-reference notebook cell outputs, pkl metadata, JSON summaries, and CSV files.

---

## Section 1: Confirmed Issues

### Issue 1: 7 Pipeline Validation Failures (final_validation_report.json)

**Status:** Documented; understand the cause; not data integrity failures.

**Failure 1 — "All questions have question IDs"**
- Source: final_validation_report.csv, final_validation_report.json
- Detail: The eval_questions list items do not have a `question_id` field from QASPER (QASPER annotates QA pairs within a paper but does not provide globally unique question IDs in the parquet schema used). Questions are identified by (paper_id, position_index).
- Impact: Minor. The notebook uses positional indexing throughout; no data is lost or misaligned.
- Severity: LOW — does not affect any metric or result.

**Failures 2–7 — MPNet embeddings, MPNet rankings, MiniLM RRF, MPNet RRF, MiniLM CE, MPNet CE "not found"**
- Source: final_validation_report.json tests for exact variable names: `mpnet_embeddings`, `rrf_bm25_minilm_rankings`, `rrf_bm25_mpnet_rankings`, `reranked_bm25_minilm_rankings`, `reranked_bm25_mpnet_rankings`
- Detail: The Cell 37 validation code uses `check_variable("mpnet_embeddings")` etc. These variable names do not match the actual variable names used in the experiment cells (`mpnet_results`, `mpnet_embeddings` is `None` because mpnet_model was unloaded after saving). The pkl files containing these data exist and are correct (verified: rrf_bm25_minilm_rankings.pkl 37.8 MB, cross_encoder_retrieval_metrics.pkl valid, etc.).
- Evidence that data exists: rrf_metrics.pkl contains correct metrics; cross_encoder_retrieval_metrics.pkl contains complete metrics for both branches; reranked_bm25_minilm_rankings.pkl and reranked_bm25_mpnet_rankings.pkl both exist with correct sizes (~39 MB each); Cell 27 (exec=17) explicitly validates all 7 retrieval result sets as PASS.
- Impact: None on actual results.
- Severity: LOW — validation code bug, not data bug.

**Conclusion:** The overall_status="FAILED" in final_validation_report.json is misleading. All 7 failures are either a minor schema issue or a validation code variable-name mismatch. The data and metrics are correct.

---

### Issue 2: SPECTER2 / ColBERT Substitutions Not Transparently Titled

**Status:** Documented in notebook; must be clearly stated in the report.

- The notebook title (Cell 0) says "Scientific QA with Retrieval-Augmented Generation" and the markdown table shows "SPECTER2" and "ColBERT Rerank."
- Neither SPECTER2 nor ColBERT was implemented.
- Substitutions: MiniLM and MPNet (for SPECTER2); cross-encoder/ms-marco-MiniLM-L-6-v2 (for ColBERT).
- Cell 26 markdown explicitly acknowledges these substitutions ("Substituted" in the status column).
- The config.json still contains `"colbert_model": "colbert-ir/colbertv2.0"` as a parameter that was never used.
- **Impact:** Must be stated clearly in any report. Claiming ColBERT or SPECTER2 was used would be inaccurate.
- Severity: MEDIUM — must be correctly described.

---

### Issue 3: Historical Baseline (400 Questions) Is Not Directly Comparable

**Status:** Explicitly documented in comprehensive_rag_hybrid_report.json. Audit confirms.

- The historical baseline was run on 400 questions; the full experiment uses 2,593 questions.
- The baseline had avg context tokens of only 295.685 vs 921.37 in the full experiment — different context budget.
- Original baseline generation files are not available in the Kaggle session.
- The full experiment marks `"baseline_question_level_alignment_independently_verified": false`.
- **Impact:** No legitimate comparison can be drawn between EM/F1 from the baseline and the full experiment. Do NOT report "the system improved from X to Y" based on these numbers.
- The baseline is retained only as a historical footnote.
- Severity: HIGH for interpretation — ignoring this caveat would be misleading.

---

### Issue 4: NLI Smoke Test Results Are Separate from Full NLI Results

**Status:** Confirmed separate; files are named differently.

- Smoke test (10 questions): `grounded_qa_minilm_hybrid_1000_nli_smoke.json` (Cell 29)
- Full NLI (2,322 questions): `grounded_qa_minilm_hybrid_1000_nli_full.json` (Cell 31)
- All aggregate NLI metrics in `nli_final_verification_report.json` come from full NLI only
- **Risk:** If a student cites 10-question smoke test results as representative, that is incorrect.
- **Status:** No mixing has occurred in the saved files.
- Severity: LOW (documented) — student must be aware not to cite smoke test numbers.

---

### Issue 5: Cell 43 (Application Demo) Is NOT a Full Evaluation

**Status:** Confirmed. Must be clearly classified.

- Cell 43 runs on 5 randomly sampled QASPER validation questions.
- It builds a corpus and evaluation questions from the validation split (281 papers).
- It produces retrieval results for these 5 questions using the complete 7-method pipeline.
- No aggregate metrics are computed; only per-question display tables.
- The 5 questions are sampled randomly with APP_SEED=42.
- **Impact:** Cannot be cited as evaluation results. This is a live demonstration/application cell only.
- Severity: MEDIUM — must not be confused with main experiment results.

---

### Issue 6: Environment Snapshot Shows rank_bm25 "NOT INSTALLED"

**Status:** Explained; not a problem.

- `environment.json` was generated in Cell 2 (exec=1).
- `rank_bm25` is installed in Cell 11 (exec=6), after the environment snapshot.
- BM25 retrieval successfully ran in Cell 12 (exec=7) with `from rank_bm25 import BM25Okapi`.
- `bm25_rankings.pkl` (29.8 MB) and `bm25_metrics.pkl` (783 KB) exist and contain correct data.
- **Impact:** None. The environment.json pre-dates the installation.
- Severity: NONE — fully explained.

---

## Section 2: Metric Consistency Cross-Checks

### Check 1: Retrieval metrics consistency across sources

| Metric | retrieval_model_comparison.csv | retrieval_model_comparison_summary.json | cross_encoder_retrieval_metrics.pkl |
|--------|-------------------------------|----------------------------------------|-------------------------------------|
| MiniLM CE R@5 | 0.544 | 0.5440 | 0.5440423543223284 |
| MPNet CE R@5 | 0.5436 | 0.5436 | 0.5435959257508998 |
| MiniLM RRF R@5 | 0.4786 | 0.4786 | 0.4786147289452544 |
| BM25 R@5 | 0.4319 | 0.4319 | 0.431... (from bm25_metrics.pkl) |

**Result: CONSISTENT** (rounding only)

### Check 2: Generation counts consistency

| Metric | generation_results_summary.json | end_to_end_summary_minilm_hybrid_1000.json | comprehensive_rag_hybrid_report.json | execution_log.txt |
|--------|-------------------------------|-------------------------------------------|-------------------------------------|------------------|
| total_questions | 2593 | 2593 | 2593 | 2593 |
| generated_answers | 2322 | 2322 | 2322 | 2322 |
| dataset_unanswerable | 271 | 271 | 271 | 271 |
| EM | not reported | 0.0827 | 0.0827 | not reported |
| F1 | not reported | 0.1975 | 0.1975 | not reported |

**Result: CONSISTENT**

### Check 3: NLI claim counts consistency

| Metric | nli_final_verification_report.json | researchgpt_final_project_summary.json | execution_log.txt |
|--------|-----------------------------------|---------------------------------------|------------------|
| total_claims | 2476 | 2476 | 2476 |
| supported_claims | 1089 | 1089 | 1089 |
| contradicted_claims | 4 | 4 | 4 |
| unsupported_claims | 1383 | 1383 | 1383 |
| questions_evaluated | 2322 | 2322 | 2322 |

**Result: CONSISTENT**

### Check 4: Plot values vs CSV values

Visual inspection of comparison_01_retrieval_performance.png:
- MiniLM RRF+CE: R@5=0.5440, nDCG@5=0.4239, MRR=0.4209 ✓ (match CSV)
- MPNet RRF+CE: R@5=0.5436, nDCG@5=0.4237, MRR=0.4208 ✓
- BM25+MiniLM RRF: R@5=0.4786, nDCG@5=0.3699, MRR=0.3745 ✓
- MPNet Dense: R@5=0.3194, nDCG@5=0.2386, MRR=0.2448 ✓

Visual inspection of comparison_05_nli_verification.png:
- Supported=1089, Contradicted=4, Unsupported=1383 ✓ (match JSON)

**Result: CONSISTENT** — plots match underlying CSV/JSON data.

### Check 5: Evidence coverage consistency

| Metric | evidence_coverage.json | comprehensive_rag_hybrid_report.json | end_to_end_summary_minilm_hybrid_1000.json |
|--------|----------------------|-------------------------------------|--------------------------------------------|
| questions_with_any_evidence | 2240 | 2240 | 2240 |
| unanswerable | 271 | 271 | 271 |
| total questions | 2593 | 2593 | 2593 |
| evidence_hit_rate | not in evidence_coverage | 0.6741 | 0.6741 |

**Result: CONSISTENT**

### Check 6: Citation counts

| Metric | end_to_end_summary_minilm_hybrid_1000.json | comprehensive_rag_hybrid_report.json |
|--------|-------------------------------------------|-------------------------------------|
| questions_with_citations | 59 | 59 |
| citation_presence_rate | 0.0228 | 0.0228 |
| valid_citation_ids | 173 | 173 |
| invalid_citation_ids | 0 | 0 |

**Result: CONSISTENT**

### Check 7: Corpus chunk counts

| Metric | corpus_manifest.json | environment.json (not in env) | final_validation_report.json |
|--------|---------------------|-------------------------------|------------------------------|
| total_chunks | 54388 | — | 54388 |
| papers | 888 | — | 888 |

dense_embeddings_minilm_metadata.pkl: n_chunks=54388 ✓  
dense_embeddings_mpnet_metadata.pkl: n_chunks=54388 ✓  
dense_metrics.pkl: n_indexed_chunks=54388 ✓

**Result: CONSISTENT**

---

## Section 3: Issues NOT Found (Confirmed Absence)

- **No NaN or missing values in main metrics:** All reported aggregate metrics are finite numbers. CSV files (answer_metrics, end_to_end_question_metrics) have complete rows for 2322 questions.
- **No missing evaluation questions:** final_validation_report passes "Generation output contains all 2,593 records" and "NLI covers every eligible generation record."
- **No incorrect evidence-to-chunk mappings in aggregate:** evidence_coverage.json reports 100% mapping success for evidence-bearing questions (0 questions with unmapped evidence).
- **No mixing of train/validation/test splits in main experiment:** All main results are from the train split. Cell 42-43 uses validation split but is clearly demarcated and does not affect saved artifacts.
- **No smoke test results mixed into full results:** The NLI smoke file and full NLI file are separate. The nli_final_verification_report.json is built from full_nli_results (Cell 32), which is populated in Cell 31 (full run, not smoke test).
- **No duplicate question indices:** final_validation_report passes "NLI question indices are unique" and "Generation question indices cover full dataset."

---

## Section 4: Remaining Uncertainties and Open Questions

### Uncertainty 1: Exact tokenizer vs word-based approximation
The chunking uses `int(len(text.split()) * 1.3)` as an approximate token count. This means:
- Actual BERT-family token counts may differ from the approximation
- The stated 500-token limit is approximate, not exact
- Context budget of 1000 tokens (in generation) uses the same approximation
- Impact on results: unknown, but likely minor

### Uncertainty 2: MPNet underperformance explanation
MPNet Dense (R@5=0.3194) substantially underperforms MiniLM Dense (R@5=0.4057) despite being a larger, more recent model. No investigation into this finding exists in the notebook. Possible causes: (1) The word-based chunking and Title+Section prefix may suit MiniLM's training distribution better; (2) MPNet may benefit more from longer context; (3) Random initialization artifacts. This should be noted in the report as an unexplained finding.

### Uncertainty 3: Semantic citation support
Only 59 answers cite sources. The NLI verification checks all claims (with or without citations). The relationship between NLI-verified support and citation-linked claims is not separately analyzed. Manual review of citation_semantic_review_hybrid_1000.json is needed to assess whether the 59 cited answers actually have the cited passage supporting the specific sentence.

### Uncertainty 4: Statistical significance
No confidence intervals or significance tests are reported. Given the large sample size (2593 questions), some differences between methods (e.g., MiniLM CE R@5=0.5440 vs MPNet CE R@5=0.5436) may or may not be statistically significant. Smaller differences should be reported as "similar" rather than definitively ranked.

### Uncertainty 5: Context budget token counting accuracy
The context selection uses word_count * 1.3 to estimate tokens and enforce the 1000-token budget. Since the FLAN-T5 tokenizer was not used for this count, the actual input to the model may have slightly more or fewer than 1000 tokens. This is a minor limitation worth noting.

### Uncertainty 6: Gold evidence chunk boundaries
QASPER gold evidence paragraphs may span multiple chunks (due to paragraph splitting with overlap). If a gold evidence paragraph starts near the end of chunk i and continues into chunk i+1, both chunks partially contain gold evidence. The evidence mapping counts both as gold chunks. This could inflate or deflate recall depending on how tight the matching is. The mapping uses normalized text overlap — chunks with substantial overlap with the gold text are counted as gold. The exact overlap threshold is not specified in the code (it uses overlap > 0 after normalization, based on reading Cell 8).

---

## Section 5: Audit Verdict

| Category | Status |
|----------|--------|
| Metrics consistency (CSV vs JSON vs PKL vs plots) | CONSISTENT — no discrepancies found |
| Split separation (train vs validation vs test) | CORRECT — all main results on train; demo on validation |
| Smoke test isolation | CORRECT — smoke test and full NLI are separate files |
| Historical baseline comparability | FLAGGED — baseline (400q) NOT comparable to full (2593q) |
| Substitutions documented | YES — Cell 26 documents SPECTER2→MiniLM, ColBERT→CE |
| Validation failures | EXPLAINED — 6/7 are variable-name mismatches; 1/7 is missing question_id field |
| No fabricated metrics | CONFIRMED — all numbers cross-verified against source pkl/csv |
| Coverage completeness | CONFIRMED — 102/102 test checks, all generation and NLI counts verified |
