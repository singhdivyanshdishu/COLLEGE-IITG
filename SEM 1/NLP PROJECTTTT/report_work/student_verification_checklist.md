# Student Verification Checklist — ResearchGPT

This checklist contains facts and interpretations that you must personally verify before finalizing your report. Do not rely on AI-generated summaries as your sole evidence. Return to the notebook, data files, and your own understanding to confirm each item.

---

## Category 1: Dataset and Corpus — Things to Verify Yourself

- [ ] **Which QASPER split did you use?** Open corpus_manifest.json and confirm `"dataset_split": "train"`. Make sure you write "QASPER train split" in your report, not "validation" or "test."

- [ ] **Why did you use the train split?** Kaggle session time limit forced using the training set (which has known evidence labels). You must be able to explain this decision and its implications for evaluation validity.

- [ ] **Token approximation method:** Open Cell 6 and find `approx_token_count`. Confirm it uses `int(len(text.split()) * 1.3)`. Be ready to explain: Is this the same as a BERT tokenizer? What error does this introduce?

- [ ] **Chunk prefix design:** Confirm each chunk has `"Title: X. Section: Y.\n"` prepended. Understand why — it gives the retrieval model context about where the chunk comes from. Does this help or hurt BM25 retrieval?

- [ ] **Answer type breakdown:** Open evidence_coverage.json and check the `question_level_counts`. Confirm: extractive=1321, free_form=615, yes_no=398, unanswerable=278. Understand what each type means for EM/F1 evaluation.

---

## Category 2: Retrieval — Things to Verify Yourself

- [ ] **BM25 zero-score filtering:** Open Cell 12 and find the BM25 search function. Confirm that chunks with score ≤ 0 are excluded. Understand why this matters (26 questions get no BM25 results; this is the coverage=0.99 issue).

- [ ] **Paper-conditioned retrieval:** Confirm that both BM25 and dense retrieval are restricted to the paper's own chunks. Find the code that uses `filter_paper_id` for BM25 and `app_paper_to_chunks[paper_id]` for dense. Understand why this assumption is made and when it would fail in practice.

- [ ] **RRF formula:** Open Cell 18. Confirm the formula `1/(k0 + rank)` with k0=60, 1-based ranks. Look at the `reciprocal_rank_fusion` function. Can you trace through a manual example?

- [ ] **Cross-encoder vs ColBERT:** The notebook Cell 19 markdown says "Optional ColBERT Reranking" but Cell 20 uses `CrossEncoder`. These are different architectures. ColBERT uses late interaction (MaxSim); CrossEncoder uses full cross-attention. Be able to explain this substitution and why it happened (ragatouille not available, GPU memory constraints mentioned in Cell 0).

- [ ] **Candidate set preservation:** Open Cell 21 and find `validate_candidate_preservation`. Confirm it checks `before_ids == after_ids`. Understand: the CE only reorders candidates, it does not add or remove them. Can it ever recover gold evidence not in the top-100 from RRF? Answer: No.

- [ ] **MPNet underperformance:** Confirm that MPNet Dense R@5=0.3194 < MiniLM Dense R@5=0.4057. The notebook does not explain this. You need to either investigate (compare training data for the two models) or explicitly acknowledge it as an unexplained result in your report.

---

## Category 3: Generation — Things to Verify Yourself

- [ ] **EM/F1 protocol:** Open Cell 23 and find `compute_em` and `compute_f1`. Confirm: (1) Citation markers [Cx] are removed before comparison; (2) Articles (a, an, the) are removed; (3) Punctuation is removed; (4) Max EM and max F1 are computed independently across all references. Understand: the max is not the same as jointly maximizing — you could have max_EM from reference 1 and max_F1 from reference 2.

- [ ] **What does "unanswerable" mean here?** The 271 DATASET_UNANSWERABLE questions are not independently abstained by the model — the code explicitly checks `is_unanswerable` and skips generation. Be honest about this in your report: "dataset-driven abstention" not "model abstention."

- [ ] **Citation presence rate:** Open generation_results_summary.json or end_to_end_summary_minilm_hybrid_1000.json. Confirm 59/2322 = 2.28%. Understand: FLAN-T5-base does not reliably follow the instruction to include [Cx] markers.

- [ ] **Context token budget:** Confirm MAX_CONTEXT_TOKENS=1000 in Cell 22. The average context is 921 tokens. The token counting uses the same word×1.3 approximation as chunking — the actual tokenizer may see a different count.

- [ ] **What is the generation model actually doing?** Run a few example answers through your head. For question idx=23 ("How many questions are in the dataset?"), EM=1.0 means the model output exactly "2,714" (or close enough after normalization). For most other questions, EM=0. Why might that be?

---

## Category 4: NLI — Things to Verify Yourself

- [ ] **Hypothesis construction:** Open Cell 28 or 29 and find the `split_answer_claims` and hypothesis-building logic. Confirm the template: "The answer to '...' is [claim]." or "The method or explanation is [claim]." Does this template always make sense? Think of cases where it would produce an unnatural NLI query.

- [ ] **NLI threshold:** Confirm CITATION_SUPPORT_THRESHOLD=0.50 in Cell 28/29. Understand: a claim is SUPPORTED if the best individual passage has entailment_score ≥ 0.50 AND entailment > contradiction. If you changed the threshold to 0.70, the support rate would drop.

- [ ] **Smoke test vs full run:** Confirm that grounded_qa_minilm_hybrid_1000_nli_smoke.json (10 questions) and grounded_qa_minilm_hybrid_1000_nli_full.json (2,322 questions) are separate files. The full report uses only the full run.

- [ ] **What does "INSUFFICIENT_EVIDENCE" actually mean?** It means no individual evidence passage and no 2-passage combination exceeded the entailment threshold of 0.50. It does NOT mean the answer is wrong — it means the NLI model cannot confirm it from the retrieved evidence. Some claims may be factually correct but expressed differently from the evidence.

- [ ] **Low support rate interpretation:** The claim support rate is 44.0%. Before writing "the model is poorly grounded," ask: Is the hypothesis template appropriate? Are short answers (e.g., "positive and negative") well-handled by NLI? What does the nli_score_distribution.csv show about the distribution of entailment scores?

---

## Category 5: Critical Accuracy Items for Your Report

- [ ] **Never write that SPECTER2 was used.** The project implemented MiniLM and MPNet. Cell 0 mentioned SPECTER2 as a target; Cell 26 shows it was substituted.

- [ ] **Never write that ColBERT was used.** Cross-encoder/ms-marco-MiniLM-L-6-v2 was used. These are different architectures.

- [ ] **Never compare the 400-question baseline to the 2,593-question full experiment.** They are not comparable (different question sets, different context budgets). Both the notebook (Cell 24) and comprehensive_rag_hybrid_report.json explicitly mark this NOT_DIRECTLY_COMPARABLE.

- [ ] **Never cite Cell 43 as a full evaluation.** It is a 5-question demo on the validation split. Any metrics from Cell 43 represent 5 questions — not statistically meaningful.

- [ ] **Always specify "QASPER train split" when reporting metrics.** The results are NOT on a held-out test set.

- [ ] **Do not describe the 7 validation failures as "data failures."** They are variable-name lookup failures in the validation script. All data exists and was used correctly. The pkl files confirm this.

---

## Category 6: Interpretations That Need Your Own Reasoning

These are questions the analysis materials cannot answer for you. You must form your own position.

- [ ] **Why does paper-conditioned retrieval make sense for QASPER?** Think about what it means for a retrieval model to know which paper a question is about. Does this make the task easier than open-domain retrieval?

- [ ] **What explains BM25 outperforming MiniLM Dense on scientific QA?** Consider: Are QASPER answers typically short factual strings (model names, numbers, technique names)? Would exact lexical matching find these better than semantic similarity?

- [ ] **What would you need to do to compare generation quality across retrieval methods?** The current experiment uses only the MiniLM branch for generation. If you had run generation with BM25 only vs. the full pipeline, what would you expect?

- [ ] **Why does the cross-encoder achieve better MRR@5 than Recall@5 improvement?** R@5 gain is about recall (finding gold evidence). MRR@5 gain is about ranking the gold evidence higher. What does it tell you about the CE's capability?

- [ ] **Is EM=0.083 a "good" or "bad" result for FLAN-T5-base on this task?** Look at QASPER leaderboard results (you would need to find these yourself). Compare to other models. Is FLAN-T5-base the appropriate model for this task?

- [ ] **The NLI support rate is 44%. Is this good or bad, and why?** Consider: Is this task inherently hard for NLI? Are the hypotheses well-formed? Is the evidence comprehensive enough?

---

## Category 7: Technical Concepts You Must Be Able to Explain

Before your presentation, make sure you can explain these in your own words:

- [ ] **What is Reciprocal Rank Fusion and why is k0=60?**
- [ ] **What is the difference between a cross-encoder and a bi-encoder?**
- [ ] **What is Maximal Marginal Relevance (MMR) and how does λ control the tradeoff?**
- [ ] **What is nDCG@5 and how does it differ from Recall@5?**
- [ ] **What is natural language inference (NLI) and what are entailment, contradiction, neutral?**
- [ ] **Why is EM a strict metric? What kind of answers benefit from it vs. F1?**
- [ ] **What does "paper-conditioned" retrieval mean and what are its limitations?**
- [ ] **What is a sentence transformer and how does it produce embeddings?**

---

## Category 8: Figures to Verify Before Using

- [ ] **comparison_01_retrieval_performance.png:** Open the image. Confirm the values on the bars match retrieval_model_comparison.csv. In particular: MiniLM RRF+CE R@5=0.5440 ✓, MPNet Dense R@5=0.3194 ✓.

- [ ] **comparison_05_nli_verification.png:** Confirm Supported=1089, Contradicted=4, Unsupported=1383. Note: the CONTRADICTED bar is barely visible in the chart (4 vs 1383). Mention this in your caption.

- [ ] **Any system diagram you create:** Make sure it shows cross-encoder (not ColBERT) and MiniLM/MPNet (not SPECTER2).

---

## Category 9: Pre-Submission Checklist

- [ ] Report is 10–12 pages in the ACL 2023 format (Times 11pt body, 12pt section titles, 10pt abstract/captions/bibliography, A4, 0.98 in margins, 1.05 line spacing, justified)
- [ ] Limitations section is present (mandatory), placed after Conclusion, before References
- [ ] All metrics cite their source file and evaluation conditions (split, n, metric definition)
- [ ] SPECTER2 and ColBERT are described as originally planned but not implemented
- [ ] Train split is clearly identified; no claim that results are on a held-out test set
- [ ] The 400-question baseline is mentioned only as historical documentation (not compared to 2593-question results)
- [ ] Cell 43 is described as a demo, not an evaluation
- [ ] The 7 validation failures are described as variable-name lookup issues, not data failures
- [ ] All figures have captions in 10pt that describe what the figure shows and its data source
- [ ] References section includes QASPER paper (Dasigi et al. 2021), RRF (Cormack et al. 2009), and relevant model papers
