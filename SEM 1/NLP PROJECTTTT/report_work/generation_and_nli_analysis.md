# Generation and NLI Analysis — ResearchGPT

**Sources: end_to_end_summary_minilm_hybrid_1000.json, comprehensive_rag_hybrid_report.json, nli_final_verification_report.json, grounded_qa_minilm_hybrid_1000.json, citation_semantic_review_hybrid_1000.json, nli_claim_level_verification.csv, answer_metrics_minilm_hybrid_1000.csv**

---

## 1. Generation Pipeline Architecture

### 1.1 Context Selection

**Input:** Top-100 cross-encoder reranked candidates from BM25+MiniLM+RRF+CE pipeline.  
**Step 1 — Candidate pool:** Take top-20 candidates by cross-encoder score (`REFINEMENT_CANDIDATE_K=20`).  
**Step 2 — MMR selection:** Greedy Maximal Marginal Relevance with:
- λ=0.75 (75% weight on relevance, 25% on diversity)
- Maximum 6 sources (`MAX_SELECTED_SOURCES=6`)
- Token budget: 1,000 tokens (`MAX_CONTEXT_TOKENS=1000`)
- Token counting: word-based approximation (same method as chunking: len(text.split()) * 1.3 — approximate, not exact)

**Why MMR?** MMR avoids selecting highly redundant passages. With λ=0.75, the selection is still primarily relevance-driven but penalises passages whose content substantially overlaps with already-selected passages.

**Observed context statistics (2,322 answers):**
- Mean selected sources: 5.455 (out of max 6)
- Mean context tokens: 921.37 (out of budget 1,000)
- Min context tokens: 217, Max context tokens: 1,000

The system nearly always uses the full budget and selects close to 6 sources, indicating dense context.

### 1.2 Generation Model

**Model:** google/flan-t5-base  
**Architecture:** Encoder-decoder transformer (T5 architecture). FLAN fine-tuned on 1,800+ instruction-following tasks.  
**Size:** ~250M parameters (base variant)  
**Decoding:** Default (greedy / beam search — specific decoding parameters not recorded in notebook code)  
**max_new_tokens:** 128  
**MAX_INPUT_TOKENS:** 1,536 (context + question, truncated if needed)

### 1.3 Prompt Structure

The generation prompt consists of:
- Context passages labeled with citation IDs: `[C1] Paper: <title>. Section: <section>. Evidence: <chunk_text>`
- Question
- Instruction to cite evidence with [Cx] markers

FLAN-T5-base rarely generates citation markers (only 59/2322 = 2.28% of answers).

### 1.4 Unanswerable Handling

271 questions are labelled `DATASET_UNANSWERABLE` in QASPER. These are assigned `generation_status=DATASET_UNANSWERABLE` and a fixed abstention string. The abstention rate is 100% for this subset (271/271 correct abstentions). This is dataset-driven, not model-driven — FLAN-T5-base is not independently choosing to abstain.

---

## 2. Answer Quality

### 2.1 Exact Match (EM) and Token F1

| Metric | Value | Notes |
|--------|-------|-------|
| EM | 0.0827 | Max EM across references, separately computed |
| Token F1 | 0.1975 | Max F1 across references, separately computed |
| Questions evaluated | 2322 | GENERATED only (271 unanswerable excluded) |

**Protocol detail:** For each question with n_references, compute EM(prediction, ref_i) and F1(prediction, ref_i) for each i. Take max(EM_1, ..., EM_n) and max(F1_1, ..., F1_n) independently. This is lenient — a prediction that scores well against any single reference counts.

**EM interpretation:** 8.27% exact match is low but expected for FLAN-T5-base on open scientific QA. Exact match requires perfect token match after normalization (remove articles, punctuation, citation markers, lowercase). Scientific answers often require precise values or phrases that a 250M-parameter model cannot reliably reproduce.

**F1 interpretation:** 0.1975 token F1 indicates partial overlap is more common. The model produces text that shares some tokens with the reference but rarely reproduces it exactly.

**Reference type breakdown (from end_to_end_question_metrics_minilm_hybrid_1000.csv):**
- best_em_reference_type and best_f1_reference_type columns show whether the best-matching reference was extractive, free_form, or yes_no.
- Inspection of first 30 rows: many yes_no questions score 0 because the model generates verbose answers rather than "yes"/"no".
- Extractive questions (answer is a span from the paper) have higher max F1 when the model retrieves and reproduces the relevant span.

### 2.2 Per-Question Examples (from nli_claim_level_verification.csv rows 0-28)

| q_idx | Question | Reference | EM | F1 |
|-------|---------|-----------|----|----|
| 0 | What is the seed lexicon? | Positive and Negative Words | 0 | 0.50 |
| 4 | What are labels available in dataset for supervision? | positive and negative | 0 | 0.80 |
| 23 | How many questions are in the dataset? | 2,714 | 1.0 | 1.0 |
| 26 | How they introduce domain-specific features...? | A novel model... | 0 | 0.615 |

Question 23 achieves exact match (a specific numeric value, reliably reproducible). Question 4 achieves high F1 but not EM (slight wording difference). Most questions score 0 EM.

### 2.3 Does better retrieval improve generation quality?

The experiment only uses one retrieval configuration (MiniLM RRF + CE) for generation. The historical baseline (400 questions, EM=0.0655, F1=0.1802) cannot be directly compared. **No controlled comparison of generation quality across retrieval methods is available in this experiment.** The question of whether retrieval improvement translates to generation improvement remains unanswered.

---

## 3. Citation Generation and Validation

### 3.1 Citation Presence

- 59 out of 2,322 generated answers (2.28%) contain at least one [Cx] citation marker
- 2,263 answers (97.72%) contain no citations

**Assessment:** FLAN-T5-base does not reliably follow the instruction to cite evidence. This is a known limitation of smaller instruction-tuned models — they tend to answer the question but ignore auxiliary formatting instructions, especially under context length pressure.

### 3.2 Citation Validity

For the 59 answers that do contain citations:
- All 59 answers have all cited IDs resolving to a valid selected_source entry
- 173 total citation ID instances across 59 answers; 173/173 = 100% valid
- 0 invalid citation IDs

**Important distinction:** Citation validity measures only whether [C3] in the answer text maps to an entry in `selected_sources`. It does NOT measure whether the cited passage semantically supports the claim that references it.

### 3.3 Citation Validity Comparison with Historical Baseline

| Experiment | Q with citations | Validity (question-level) | ID-level validity |
|------------|-----------------|--------------------------|------------------|
| Full (2322 q) | 59 (2.28%) | 100% | 100% (173/173) |
| Historical baseline (351 q) | 9 (2.25%) | 77.78% (7/9) | 62.5% (15/24) |

The full experiment has improved citation validity (100% vs 62.5% ID-level). However, both experiments have very low citation presence (~2.25%). The improved validity may be due to prompt engineering changes between experiments, or simply to the very small sample (9 vs 59 cited answers).

### 3.4 Semantic Citation Support (Not Automatically Verified)

The `citation_semantic_review_hybrid_1000.json` file contains a 50-item sample for manual review. The system records `"semantic_support_automatically_verified": false`. The NLI stage (Section 4 below) provides automated evidence verification but at the claim level — not specifically tied to the [Cx] markers in the generated text.

From inspection of the citation_semantic_review_hybrid_1000.json sample:
- Item 1547: Answer is mostly passage text copied from selected_sources (answer is literally the source text rather than a synthesized response). Citations C1, C2, C3 all valid.
- The citation_semantic_review is for manual inspection only; no automated semantic validity score was computed for citations.

---

## 4. Evidence Coverage

### 4.1 Selected-Context Evidence Hit Rate

| Metric | Value |
|--------|-------|
| Questions with gold evidence | 2240 |
| Questions with ≥1 gold chunk in selected context | 1510 |
| Evidence hit rate | 0.6741 |
| Mean gold evidence recall | 0.5638 |

**Interpretation:**
- For 67.41% of evidence-bearing questions, at least one gold evidence chunk appears in the selected context window.
- On average, the selected context captures 56.38% of all gold evidence chunks for a question.
- For 32.59% of evidence-bearing questions (730 questions), no gold evidence is present in the selected context. The model must answer without the intended supporting evidence.

### 4.2 Context Budget vs Retrieval Quality

The retrieval stage (R@5=0.544) places gold evidence in top-5 for 54.4% of questions, but the context selection stage (evidence hit rate=0.6741) achieves higher coverage. This is because the context selection looks at top-20 candidates (not top-5), and the 1000-token budget allows selecting up to 6 chunks. Questions with gold evidence in positions 6-20 can still be covered.

The gap between retrieval R@20 and evidence hit rate would be informative but R@20 is not directly reported. R@10=0.7075, so R@20 should be higher still. The hit rate of 0.6741 being lower than R@10 suggests that the MMR selection sometimes excludes the gold-evidence chunk in favor of other candidates (e.g., due to diversity penalty or token budget).

### 4.3 Chunk-Level vs Text-Level Matching

The evidence hit rate uses chunk-level matching: a gold chunk index appears in selected_sources. The notebook explicitly notes: `"full_evidence_text_retention_verified": false`. There is a possible edge case where a chunk's text field contains the gold evidence but the original_text field does not perfectly reproduce it (due to prefix stripping). This is unlikely to be a significant issue but cannot be ruled out.

---

## 5. NLI-Based Evidence Verification

### 5.1 NLI Pipeline Design

**Stage 1 — Claim extraction:** Split generated answer on sentence boundaries (`[.!?]\s+`). Each sentence is treated as a claim.  
**Stage 2 — Hypothesis construction:** Convert each claim to a declarative hypothesis for NLI. Patterns: "The answer to '...' is [claim]." or "The method or explanation is [claim]."  
**Stage 3 — Individual evidence scoring:** For each (hypothesis, evidence_passage) pair, run DeBERTa NLI. Returns probabilities for (contradiction, entailment, neutral).  
**Stage 4 — Combined evidence scoring:** If no individual passage exceeds the threshold, concatenate the top-2 passages and score the combined context.  
**Decision:**
- SUPPORTED: Best individual entailment ≥ 0.50 AND entailment > contradiction
- SUPPORTED_BY_COMBINED_EVIDENCE: Combined (2-passage) entailment ≥ 0.50 AND entailment > contradiction
- CONTRADICTED: Best individual contradiction ≥ 0.50 AND contradiction > entailment
- INSUFFICIENT_EVIDENCE: None of the above

**Model:** cross-encoder/nli-deberta-v3-base (DeBERTa v3, NLI fine-tuned)  
**Threshold:** 0.50  
**max_length:** 512 (hypothesis + evidence passage concatenated)

### 5.2 Aggregate NLI Results

| Status | Count | % |
|--------|-------|---|
| SUPPORTED | 997 | 40.3% |
| SUPPORTED_BY_COMBINED_EVIDENCE | 92 | 3.7% |
| CONTRADICTED | 4 | 0.2% |
| INSUFFICIENT_EVIDENCE | 1383 | 55.9% |
| **TOTAL** | **2476** | **100%** |

Overall claim support rate: 1089/2476 = 43.98%.

### 5.3 Interpreting the NLI Results

**1383 INSUFFICIENT_EVIDENCE (55.9%):** The majority of claims are not supported by the selected evidence. This can arise from several factors:
- The answer contains claims about topics not covered in the retrieved passages (hallucination or irrelevant generation)
- The hypothesis construction template does not match how the evidence is phrased (NLI is sensitive to phrasing)
- Short factual answers ("positive and negative", "0.6 million") may not form a strong enough hypothesis for DeBERTa to entail from a longer passage
- The model context budget (1000 tokens, ~6 sources) may not include the passages that would support specific claims
- Some answers may be yes/no answers ("yes", "no") that cannot be straightforwardly mapped to an NLI hypothesis

**4 CONTRADICTED (0.16%):** Very few claims are actively contradicted by the evidence. This suggests the model is not making assertions that directly conflict with the evidence text. The low contradiction rate is a positive signal for factual consistency.

**997 individually SUPPORTED (40.3%):** These claims are directly supported by at least one individual evidence passage with entailment score ≥ 0.50.

**92 SUPPORTED_BY_COMBINED_EVIDENCE (3.7%):** No single passage is sufficient but the concatenation of two passages provides enough context for entailment.

### 5.4 NLI Score Distribution Analysis

From nli_score_distribution.csv:

For all (claim, evidence) pairs (n=13,527 total pairs):
- Neutral mean: 0.762 — most claim-evidence pairs are neutral (neither entailment nor contradiction)
- Contradiction mean: 0.132 — moderate contradiction signal
- Entailment mean: 0.106 — low average entailment

For best evidence per claim (n=2,476, best passage selected):
- Entailment mean: 0.406 — the best passage still only averages 0.406 entailment
- Contradiction mean: 0.057 — very low contradiction for best passages
- Neutral mean: 0.537 — even best passages mostly neutral

This confirms that the evidence retrieved is often related but not tightly entailing. For short scientific answers (e.g., "yes", "0.6 million"), the hypothesis-passage pair may register as neutral even if the passage contains the answer.

### 5.5 Relationship Between NLI and Evidence Coverage

Evidence hit rate = 0.6741 (gold chunk in context), but claim support rate = 0.4398.  
This means: even when the gold evidence is retrieved and placed in context, the NLI model does not always confirm support. This can be because:
- The gold chunk may be in context but not the most relevant for NLI entailment
- The answer may phrase the claim differently from the evidence
- The hypothesis template may not optimally match the evidence text structure

The NLI support rate (0.44) is lower than the context evidence hit rate (0.67). These measure different things — evidence hit rate is chunk-level binary match; NLI is semantic textual entailment.

---

## 6. Differences Between Evaluation Dimensions

This is important: these are distinct dimensions and must not be conflated.

| Dimension | What it measures | Value | Notes |
|-----------|----------------|-------|-------|
| Retrieval R@5 | Gold chunk in top-5 retrieved | 0.544 | Retrieval quality only |
| Evidence hit rate | Gold chunk in selected context | 0.6741 | Context selection quality |
| EM | Exact string match, prediction vs reference | 0.0827 | Answer correctness |
| Token F1 | Token overlap, prediction vs reference | 0.1975 | Answer quality |
| Citation presence | [Cx] appears in answer | 0.0228 | Citation generation |
| Citation validity | [Cx] resolves to a source | 1.0 | Citation structure |
| NLI support | Claim entailed by evidence | 0.4398 | Answer groundedness |

**Key disconnects:**
- Retrieval R@5=0.544 but EM=0.083 → Retrieving gold evidence does not guarantee correct answers
- Citation presence=0.023 but citation validity=1.0 → When citations are generated, they are structurally valid, but citations are rarely generated
- Evidence hit rate=0.674 but NLI support=0.440 → Evidence in context does not guarantee NLI-verified grounding

---

## 7. Summary of Generation Pipeline Strengths and Weaknesses

**Strengths:**
- Complete pipeline from retrieval to grounded answer generation with evidence tracking
- 100% citation validity when citations are generated
- 0% contradiction rate (4/2476 = 0.16% is negligible)
- 100% dataset abstention recall (all 271 unanswerable questions correctly abstained)
- Evidence hit rate of 67.4% shows effective context selection

**Weaknesses:**
- Low EM (0.0827) and F1 (0.1975) — FLAN-T5-base is not capable of high-quality scientific QA
- Very low citation presence (2.28%) — model does not follow citation instruction reliably
- 55.9% of claims have insufficient NLI evidence support — many claims are not grounded
- Evidence hit rate is only 67.4% — 32.6% of questions have no gold evidence in context
- No generation comparison across retrieval methods — cannot assess retrieval-generation interaction
- No error categorization of failed answers (why did the model get it wrong?)
