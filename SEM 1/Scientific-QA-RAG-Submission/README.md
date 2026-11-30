# Scientific QA with Retrieval-Augmented Generation
## A Hybrid Retrieval → Reranking → Grounded Generation Pipeline

**Course project — Final submission**  
**Deadline:** October 31, 2026, 23:59

---

## What this repository contains

This is the **deliverables directory** for the course project. It contains:

- Reproducible Jupyter notebook, experiment scripts, and execution instructions
- Results, figures, and logs produced by running the pipeline
- Configuration files for the ablation experiments
- References to the original codebase (read-only)

**The original implementation lives here (read-only):**  
`/home/dishughost/RAG-for-Scientific-QA`

All new work — notebooks, scripts, outputs, and figures — is kept here to preserve
the integrity of the original codebase.

---

## Directory structure

```
Scientific-QA-RAG-Submission/
├── README.md                          ← this file
├── execution_instructions.md          ← exact step-by-step commands to reproduce everything
├── notebooks/
│   └── scientific_qa_rag.ipynb        ← main notebook: dataset, experiments, results, figures
├── src/
│   ├── run_ablations.py               ← ablation runner (conditions A–D)
│   └── compute_retrieval_metrics.py   ← Recall@K, Precision@K, MRR@K computation
├── configs/
│   └── experiments.yaml               ← experiment hyperparameters and condition definitions
├── data/
│   └── README.md                      ← explains where large files live (not committed here)
├── results/
│   ├── experiment_log.md              ← chronological run log (fill in as you execute)
│   ├── metrics.csv                    ← aggregated retrieval metrics (written by scripts)
│   ├── ablations.csv                  ← ablation evidence recall (written by run_ablations.py)
│   └── figures/                       ← plots (written by the notebook)
├── reports/                           ← ACL-format paper (to be written)
└── presentation/                      ← slides and video script (to be written)
```

---

## Pipeline summary

The system implements a four-stage RAG pipeline for scientific question answering:

| Stage | Description | Key component |
|-------|-------------|---------------|
| 1 | Hybrid retrieval | BM25 (rank-bm25) + SPECTER2 (dense) fused with RRF |
| 2 | Reranking | ColBERT v2 late-interaction MaxSim (`colbert-ir/colbertv2.0`) |
| 3 | Evidence gate | Corrective RAG (CRAG) — 3-way Correct/Ambiguous/Incorrect |
| 4 | Generation | Llama-3.1-8B-Instruct via Ollama/vLLM/HF with `[Doc N]` citations |

Dataset: **QASPER** (Dasigi et al., NAACL 2021) — 1585 NLP papers, 5049 QA pairs.

---

## Published results (original evaluation, GPU environment)

150 questions, 128 scored (Prometheus 2 judge, Lightning Studio, L40S 46GB):

| Metric | Score |
|--------|-------|
| Context Precision | 0.5645 |
| Context Recall | 0.3902 |
| Faithfulness | 0.7160 |
| Answer Relevancy | 0.5879 |
| Answer Correctness | 0.4668 |
| ALCE Citation F1 | 0.6556 |

---

## How to reproduce

See `execution_instructions.md` for complete step-by-step commands.

Quick summary:

```bash
# 1. Install Python 3.10 (required by the adapters library)
uv python install 3.10.22

# 2. Create and populate the virtual environment
cd /home/dishughost/RAG-for-Scientific-QA
uv venv --python 3.10.22 .venv
uv pip install --python .venv/bin/python -r requirements.txt
uv pip install --python .venv/bin/python faiss-cpu

# 3. NLTK data
.venv/bin/python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab'); nltk.download('stopwords')"

# 4. Build indices (~2–6h on CPU)
.venv/bin/python -m src.pipeline_ingest

# 5. Run ablation experiments (no LLM needed)
.venv/bin/python /home/dishughost/Scientific-QA-RAG-Submission/src/run_ablations.py \
    --condition all --num-samples 150 \
    --out /home/dishughost/Scientific-QA-RAG-Submission/results/ablations.csv

# 6. Compute Recall@K / Precision@K / MRR@K
.venv/bin/python /home/dishughost/Scientific-QA-RAG-Submission/src/compute_retrieval_metrics.py \
    --from-pipeline --conditions bm25_only,dense_only,hybrid_rrf,hybrid_rerank \
    --num-samples 150 \
    --out /home/dishughost/Scientific-QA-RAG-Submission/results/metrics.csv
```

---

## Ablation conditions

| ID | Condition | Description |
|----|-----------|-------------|
| A | `bm25_only` | BM25 sparse retrieval only, ColBERT reranking applied |
| B | `dense_only` | SPECTER2 dense retrieval only, ColBERT reranking applied |
| C | `hybrid_rrf` | BM25 + dense with RRF fusion, RRF order preserved |
| D | `hybrid_rerank` | BM25 + dense with RRF, then ColBERT reranking (default) |

---

## Acknowledgments

- **QASPER dataset:** Dasigi et al. (2021), NAACL. https://huggingface.co/datasets/allenai/qasper
- **SPECTER2:** Singh et al. (2022). https://huggingface.co/allenai/specter2_base
- **ColBERT v2:** Santhanam et al. (2022), NAACL. https://huggingface.co/colbert-ir/colbertv2.0
- **RAGatouille:** https://github.com/bclavie/RAGatouille
- **CRAG:** Yan et al. (2024), AAAI. https://arxiv.org/abs/2401.15884
- **RRF:** Cormack et al. (2009). Reciprocal rank fusion outperforms condorcet and individual rank learning methods.
- **OP-RAG:** Yu et al. (2024). https://arxiv.org/abs/2409.01666
- **HyDE:** Gao et al. (2022). https://arxiv.org/abs/2212.10496
- **Prometheus 2:** Kim et al. (2024). https://arxiv.org/abs/2405.01535
- **ALCE:** Gao et al. (2023), EMNLP. https://github.com/princeton-nlp/ALCE
- **MiniCheck:** Tang et al. (2024). https://arxiv.org/abs/2404.10774
- **DSPy:** Khattab et al. (2023). https://github.com/stanfordnlp/dspy

Original pipeline implementation by Gabin Maxime Nguegnang (see `setup.py`).
