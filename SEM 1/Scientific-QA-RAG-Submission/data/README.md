# data/

This directory is intentionally empty.

Large artifacts (FAISS indices, BM25 indices, QASPER dataset, model weights, HuggingFace
cache) are NOT stored here. They live inside the original repository or in system cache
directories and are excluded from the submission to keep it small.

## Where data actually lives (after building)

| Artifact | Location | Size estimate |
|----------|----------|---------------|
| FAISS dense index | `RAG-for-Scientific-QA/data/indices/dense.index` | ~800 MB |
| Chunk metadata | `RAG-for-Scientific-QA/data/indices/dense.index.meta` | ~200 MB |
| BM25 index | `RAG-for-Scientific-QA/data/indices/sparse.pkl` | ~150 MB |
| QASPER dataset | `~/.cache/huggingface/datasets/allenai___qasper/` | ~500 MB |
| SPECTER2 weights | `~/.cache/huggingface/hub/models--allenai--specter2_base/` | ~450 MB |
| ColBERT v2 weights | `~/.cache/huggingface/hub/models--colbert-ir--colbertv2.0/` | ~440 MB |
| Ollama model | `~/.ollama/models/` | 2–4 GB |

## Experiment outputs (written here by scripts)

- `retrieval_eval.csv` — written by `evaluate_retrieval.py`
- `ablation_*.csv` — written by `run_ablations.py`
- `predictions_ollama.csv` — written by `generate_predictions.py`

These files will appear here after running the experiments.
