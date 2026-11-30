# Execution Instructions
## Scientific QA with RAG — Step-by-Step Reproducibility Guide

**Deadline:** October 31, 2026, 23:59  
**Environment:** CPU-only laptop, Python 3.14.8 system, uv 0.13.0  
**Repository (read-only):** `/home/dishughost/RAG-for-Scientific-QA`  
**Deliverables directory:** `/home/dishughost/Scientific-QA-RAG-Submission`

---

## Critical constraints (confirmed by audit)

- **No GPU.** There is no NVIDIA GPU, CUDA, or `/dev/nvidia*` on this machine.
- **No conda.** FAISS GPU is unavailable; only `faiss-cpu` (pip) can be used.
- **No ollama installed.** Must be installed for CPU-based LLM generation.
- **Python 3.10 required.** System is Python 3.14.8; uv must download 3.10.22.
- **PyPI reachable via uv.** HuggingFace Hub is reachable. Regular pip/curl to pypi.org is blocked; always use `uv pip install`.
- **Original repository is read-only.** Every file you create goes into `Scientific-QA-RAG-Submission/` or into a venv *inside* the project directory as permitted.

---

## STEP 0 — Verify working directory is correct

```bash
# All commands below must be run from the RAG-for-Scientific-QA directory
# unless explicitly stated otherwise.
cd /home/dishughost/RAG-for-Scientific-QA
pwd
# Expected: /home/dishughost/RAG-for-Scientific-QA

git status
# Expected: nothing to commit, working tree clean
```

---

## STEP 1 — Install Python 3.10.22 via uv

The project requires Python 3.10 (`adapters` pins `transformers~=4.51` which does not
support Python 3.14). uv can download and manage Python versions locally.

```bash
# Download and install Python 3.10.22 (stored in ~/.local/share/uv/python)
# This does NOT modify your system Python.
uv python install 3.10.22

# Verify
uv python find 3.10
# Expected: something like /home/dishughost/.local/share/uv/python/cpython-3.10.22-.../bin/python3.10
```

**What this does:** Downloads a self-contained CPython 3.10.22 binary into your
uv-managed Python store. Does not affect `/usr/bin/python3`.

**Where files land:** `~/.local/share/uv/python/cpython-3.10.22-linux-x86_64-gnu/`

---

## STEP 2 — Create the project virtual environment

```bash
# From: /home/dishughost/RAG-for-Scientific-QA
uv venv --python 3.10.22 .venv

# Verify
.venv/bin/python --version
# Expected: Python 3.10.22
```

**What this does:** Creates `.venv/` inside the repo directory with Python 3.10.22.
This is where `run_evaluation.sh` expects the venv (it looks for `.venv/bin/activate`).
The `.gitignore` already lists `.venv`.

---

## STEP 3 — Install the project dependencies

This installs all packages listed in `requirements.txt` plus the package itself
(editable install via `setup.py` so `from src.xxx import ...` works).

```bash
# From: /home/dishughost/RAG-for-Scientific-QA
uv pip install --python .venv/bin/python -r requirements.txt

# Verify key packages
.venv/bin/python -c "import faiss; print('faiss ok')"
.venv/bin/python -c "import datasets; print('datasets ok')"
.venv/bin/python -c "import adapters; print('adapters ok')"
.venv/bin/python -c "from ragatouille import RAGPretrainedModel; print('ragatouille ok')"
.venv/bin/python -c "import rank_bm25; print('bm25 ok')"
```

**Note on FAISS:** `requirements.txt` comments out the pip FAISS line and recommends conda.
Since conda is unavailable, install the CPU pip build manually:

```bash
uv pip install --python .venv/bin/python faiss-cpu==1.9.0
# If 1.9.0 is unavailable via uv, try:
uv pip install --python .venv/bin/python "faiss-cpu>=1.7.0,<2.0.0"
```

**Note on transformers version conflict:** `adapters==1.2.0` pins `transformers~=4.51`.
Do NOT upgrade transformers beyond 4.51.x in `.venv`. The install should resolve this
automatically from `requirements.txt`.

---

## STEP 4 — Download NLTK data (required by BM25 tokenizer)

```bash
.venv/bin/python -c "
import nltk
nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('stopwords')
print('NLTK data downloaded.')
"
```

**Where files land:** `~/nltk_data/` (default NLTK data path).

---

## STEP 5 — Install ollama (required for CPU-based LLM generation)

Ollama is the CPU-compatible LLM backend. Without a GPU, it is the only viable
generation backend.

```bash
# Install ollama (this downloads a ~50MB binary)
curl -fsSL https://ollama.com/install.sh | sh
# OR, if the install script is blocked, download directly:
# https://github.com/ollama/ollama/releases/latest

# Verify
ollama --version
```

**Then pull a model.** Llama 3.1-8B is too large for CPU inference in reasonable time.
Use a smaller quantized model:

```bash
# Start the ollama daemon in a background terminal
ollama serve &

# Pull a small model suitable for CPU (3-4 GB):
ollama pull llama3.2:3b        # 3B params, ~2GB, good quality
# OR for even faster inference:
ollama pull phi3:mini          # Microsoft Phi-3 3.8B, ~2.3GB

# Verify
ollama list
```

**Important:** For the evaluation experiments (retrieval metrics), the LLM generator
is NOT needed. `evaluate_retrieval.py` runs stages 1–3 only (no generation call).

---

## STEP 6 — Set HuggingFace token (required for Llama 3.1-8B only)

If using the `transformers` or `vllm` backend with the gated Llama model:

```bash
export HF_TOKEN="hf_YOUR_TOKEN_HERE"
# Add to ~/.bashrc or ~/.bash_profile for persistence
```

**Not required** for:
- Ollama backend (pulls from Ollama's registry, not HuggingFace)
- SPECTER2 encoder (public model)
- ColBERT v2 (public model)
- QASPER dataset (public)

---

## STEP 7 — Build the FAISS + BM25 indices (required before any retrieval)

This is the most time-consuming step. It downloads QASPER (~500MB), encodes
every chunk with SPECTER2 (CPU-slow), and builds the FAISS + BM25 indices.

**Estimated time on CPU:** 2–6 hours for the full QASPER train split (~888 papers).
For a smoke test or quick experiment, use the `--num-papers` flag (if available)
or reduce the dataset in a separate script.

```bash
# From: /home/dishughost/RAG-for-Scientific-QA
# This writes to data/indices/ inside the repo (the only place the pipeline looks)

# Full ingestion:
.venv/bin/python -m src.pipeline_ingest

# Outputs created inside the repo (permitted — these are generated artifacts):
#   data/indices/dense.index
#   data/indices/dense.index.meta
#   data/indices/dense.index.meta.sha256
#   data/indices/sparse.pkl
#   data/indices/sparse.pkl.sha256
```

**IMPORTANT:** The index files write to `data/indices/` inside the original repo.
This is necessary because `run_rag.py` has hardcoded default paths pointing there.
The source code files themselves are NOT modified. Generated data files are
expected build artifacts and are gitignored.

**Smoke-test alternative (fast):** See STEP 8.

---

## STEP 8 — Smoke test (verify the pipeline without full index)

Before running a 6-hour ingestion, confirm all imports and components load:

```bash
# From: /home/dishughost/RAG-for-Scientific-QA
.venv/bin/python -c "
from src.retrieval.chunking import QasperChunker
from src.retrieval.encoders import Specter2Encoder
from src.retrieval.sparse_store import BM25Indexer
from src.retrieval.reranker import ColBERTv2Reranker
from src.retrieval.crag_evaluator import CRAGEvaluator
print('All retrieval imports OK')
"

# Test chunker on a synthetic paper
.venv/bin/python -c "
from src.retrieval.chunking import QasperChunker
chunker = QasperChunker()
paper = {
    'id': 'test001',
    'title': 'Test Paper',
    'abstract': 'This is a test abstract about neural networks.',
    'full_text': {'section_name': ['Introduction'], 'paragraphs': [['This paper proposes a method.']]},
    'figures_and_tables': {'caption': [], 'file': []}
}
chunks = chunker.process_paper(paper)
print(f'Chunker OK: {len(chunks)} chunks produced')
for c in chunks:
    print(' -', c['chunk_type'], '|', c['text'][:60])
"
```

---

## STEP 9 — Run retrieval-only evaluation (no LLM needed)

Once indices are built, this is the key experiment. It measures evidence recall
across all retrieval configurations (BM25-only, dense-only, hybrid+reranking,
CRAG modes) without any LLM calls.

```bash
# From: /home/dishughost/RAG-for-Scientific-QA

# Default grid (18 configs × 150 questions):
.venv/bin/python -m src.evaluation.evaluate_retrieval \
    --num-samples 150 \
    --seed 20260902 \
    --out /home/dishughost/Scientific-QA-RAG-Submission/results/retrieval_eval.csv

# Baseline only (quick test, 1 config):
.venv/bin/python -m src.evaluation.evaluate_retrieval \
    --configs baseline \
    --num-samples 20 \
    --out /home/dishughost/Scientific-QA-RAG-Submission/results/retrieval_eval_smoke.csv
```

**What this does:** Loads the pipeline (stages 1–3), runs retrieval for each question,
checks whether gold evidence appears in the retrieved context, outputs a CSV.

**Outputs:** Written to `Scientific-QA-RAG-Submission/results/` (outside the repo).

---

## STEP 10 — Run ablation experiments for the submission

The four conditions in the submission:

```bash
REPO=/home/dishughost/RAG-for-Scientific-QA
OUT=/home/dishughost/Scientific-QA-RAG-Submission/results

# A: BM25 only — requires a custom script (see src/run_ablations.py)
.venv/bin/python /home/dishughost/Scientific-QA-RAG-Submission/src/run_ablations.py \
    --condition bm25_only \
    --num-samples 150 \
    --out $OUT/ablation_bm25.csv

# B: Dense only
.venv/bin/python /home/dishughost/Scientific-QA-RAG-Submission/src/run_ablations.py \
    --condition dense_only \
    --num-samples 150 \
    --out $OUT/ablation_dense.csv

# C: Hybrid RRF (no reranking)
.venv/bin/python /home/dishughost/Scientific-QA-RAG-Submission/src/run_ablations.py \
    --condition hybrid_rrf \
    --num-samples 150 \
    --out $OUT/ablation_hybrid.csv

# D: Hybrid + ColBERT reranking (default)
.venv/bin/python -m src.evaluation.evaluate_retrieval \
    --configs default \
    --num-samples 150 \
    --seed 20260902 \
    --out $OUT/ablation_full.csv
```

---

## STEP 11 — Generate predictions (requires LLM backend)

Only do this if ollama is running and a model has been pulled (STEP 5):

```bash
# Start ollama daemon first
ollama serve &
sleep 3

# From: /home/dishughost/RAG-for-Scientific-QA
GENERATOR_BACKEND=ollama \
.venv/bin/python -m src.evaluation.generate_predictions \
    --num-samples 50 \
    --seed 20260902 \
    --out /home/dishughost/Scientific-QA-RAG-Submission/results/predictions_ollama.csv
```

**Note:** Generation results write to a path you control (outside the repo).

---

## STEP 12 — Compute retrieval metrics (Recall@K, Precision@K, MRR@K)

Run the custom metrics script from the deliverables directory:

```bash
.venv/bin/python /home/dishughost/Scientific-QA-RAG-Submission/src/compute_retrieval_metrics.py \
    --retrieval-csv /home/dishughost/Scientific-QA-RAG-Submission/results/retrieval_eval.csv \
    --out /home/dishughost/Scientific-QA-RAG-Submission/results/metrics.csv
```

---

## STEP 13 — Run the Jupyter notebook

```bash
# Install Jupyter in the venv
uv pip install --python /home/dishughost/RAG-for-Scientific-QA/.venv/bin/python \
    jupyter notebook ipykernel

# Register the kernel
/home/dishughost/RAG-for-Scientific-QA/.venv/bin/python -m ipykernel install \
    --user --name rag-env --display-name "Python 3.10 (RAG)"

# Launch (from deliverables dir so relative paths resolve correctly)
cd /home/dishughost/Scientific-QA-RAG-Submission
jupyter notebook notebooks/scientific_qa_rag.ipynb
```

---

## Environment summary table

| Item | Value |
|------|-------|
| Repository | `/home/dishughost/RAG-for-Scientific-QA` (read-only) |
| Deliverables | `/home/dishughost/Scientific-QA-RAG-Submission` |
| Python version | 3.10.22 (via `uv python install 3.10.22`) |
| Virtual env | `/home/dishughost/RAG-for-Scientific-QA/.venv` |
| GPU | None (CPU only) |
| LLM backend | ollama (CPU) |
| Index location | `RAG-for-Scientific-QA/data/indices/` (built by pipeline_ingest) |
| NLTK data | `~/nltk_data/` |
| HF cache | `~/.cache/huggingface/` (auto-created on first model download) |
| uv version | 0.13.0 |

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'adapters'`**  
Run: `uv pip install --python .venv/bin/python adapters==1.2.0`

**`ModuleNotFoundError: No module named 'faiss'`**  
Run: `uv pip install --python .venv/bin/python "faiss-cpu>=1.7.0,<2.0.0"`

**`ModuleNotFoundError: No module named 'langchain.retrievers'`**  
This is handled by the compatibility shim in `src/retrieval/reranker.py`. If it still
fails, check that `langchain-core` is installed: `uv pip install --python .venv/bin/python langchain-core==1.2.25`

**`ConnectionError` when loading SPECTER2 or ColBERT**  
Set `HF_ENDPOINT` or add `--offline` mode once models are cached. First run requires internet.

**`ValueError: Integrity check FAILED for sparse.pkl`**  
The index is corrupted or was generated with a different version of the code.
Delete `data/indices/` and re-run `python -m src.pipeline_ingest`.

**Ingestion runs out of memory on CPU**  
SPECTER2 encodes in batches. Reduce batch size by setting env var:
`SPECTER2_BATCH_SIZE=8 .venv/bin/python -m src.pipeline_ingest`
(if `encoders.py` respects this env var — check the source first).


---

# KAGGLE EXECUTION GUIDE
## How to run the experiments on Kaggle (primary path)

The notebook `notebooks/scientific_qa_rag_kaggle.ipynb` is self-contained and runs
entirely inside Kaggle. It clones the source repository, installs dependencies,
builds the index, and runs all four ablations. You do not need a local GPU.

---

## Step-by-step Kaggle instructions

### 1. Create the notebook

1. Go to https://www.kaggle.com/code and click **+ New Notebook**
2. Click **File → Import Notebook**
3. Upload `notebooks/scientific_qa_rag_kaggle.ipynb` from this directory

### 2. Configure the session (REQUIRED before running)

In the Kaggle sidebar (right panel):
- **Accelerator:** Set to **GPU T4 x2** (preferred) or **GPU P100**
  - GPU is required for ColBERT reranking (Condition D) and faster SPECTER2 encoding
  - CPU-only works for Conditions A–C but index build takes 2–4 hours instead of 30–45 min
- **Internet:** Set to **On** (Settings → Internet → On)
  - Required to download QASPER, SPECTER2 weights, ColBERT weights
  - If internet is Off, the notebook will error at Cell 0 with a clear message

### 3. Check and update the repository URL (Cell 2)

The notebook clones the repo from:
```
REPO_URL = 'https://github.com/dishi125me/RAG-for-Scientific-QA.git'
```
**Update this URL** if the repository is hosted elsewhere (e.g., a different GitHub
username or a GitLab/Bitbucket URL). The repo must be public or accessible without
authentication.

To update: click into Cell 2 and change the `REPO_URL` variable before running.

### 4. Run all cells (Run All)

Click **Run All** (▶▶) and walk away. The full run takes:

| Phase | GPU (T4) | CPU only |
|-------|----------|---------|
| Install + clone | ~5 min | ~5 min |
| QASPER download | ~3 min | ~3 min |
| Smoke test (50 papers) | ~3 min | ~15 min |
| Full index (1585 papers) | ~35–45 min | ~2–4 hours |
| Ablation A (BM25) | ~1 min | ~2 min |
| Ablation B (Dense) | ~1 min | ~2 min |
| Ablation C (Hybrid RRF) | ~2 min | ~4 min |
| Ablation D (+ ColBERT) | ~15 min | SKIPPED |
| Figures + save | ~1 min | ~1 min |
| **Total** | **~65–75 min** | **~3–5 hours** |

Kaggle GPU sessions have a 12-hour limit. The full run fits comfortably.

### 5. Monitor progress

Each condition prints progress every 10 questions and saves a CSV immediately.
If the session times out partway through, any CSV that was saved is not lost.
You can download partial results and resume in a new session.

### 6. Download results

When the notebook finishes:
1. Click the **Output** tab (right panel) in Kaggle
2. Navigate to `working/results/`
3. Download all files (or use "Download output" to get a zip of everything)

### 7. Copy results to submission directory

```bash
# On your local machine, after downloading the Kaggle output zip:
unzip kaggle_output.zip -d /tmp/kaggle_out/
cp /tmp/kaggle_out/results/*.csv  /home/dishughost/Scientific-QA-RAG-Submission/results/
cp /tmp/kaggle_out/results/figures/*.png  /home/dishughost/Scientific-QA-RAG-Submission/results/figures/
```

---

## Expected output files

After a successful run, the `results/` folder will contain:

| File | Description |
|------|-------------|
| `smoke_test_results.csv` | Per-question results for 50-paper smoke test (condition A/BM25) |
| `corpus_coverage.csv` | Which questions have indexed papers; n_chunks per paper |
| `ablation_A_bm25.csv` | Per-question scores, Condition A (BM25) |
| `ablation_B_dense.csv` | Per-question scores, Condition B (SPECTER2 dense) |
| `ablation_C_hybrid_rrf.csv` | Per-question scores, Condition C (hybrid RRF) |
| `ablation_D_hybrid_rerank.csv` | Per-question scores, Condition D (+ ColBERT) — GPU only |
| `summary_ablations.csv` | Aggregated evidence recall per condition |
| `metrics_at_k.csv` | Recall@K, Precision@K, MRR@K for K ∈ {1,3,5,10,20} per condition |
| `environment.csv` | Package versions, GPU info, seed, configuration |
| `figures/ablation_evidence_recall.png` | Bar chart: evidence recall per condition |
| `figures/metrics_at_k.png` | Line chart: R@K, P@K, MRR@K curves |
| `figures/text_vs_float_recall.png` | Text vs float (table/figure) evidence recall |

---

## What the notebook guarantees

1. **Read-only repository.** The cloned repo is never modified. All outputs go to
   `/kaggle/working/results/`.

2. **Genuine ablations.** Each condition uses only its intended ranking signal:
   - A: BM25 scores from `BM25Okapi.get_scores()`
   - B: FAISS inner-product scores from `Specter2Encoder.encode()`
   - C: RRF fusion of (A) and (B) ranks, rrf_k=60
   - D: All of C's candidates reranked by ColBERT v2 MaxSim
   No cross-contamination: A, B, C call the ColBERT reranker zero times.

3. **Rank-order correctness.** Recall@K and MRR@K are computed over documents in
   their retrieval score order (highest score = rank 1), not paper reading order.
   Four inline unit tests verify this before any experiment runs.

4. **Corpus coverage reported.** Questions whose paper is not in the index produce
   0 retrieved chunks and score 0 on all metrics. They are NOT silently excluded.
   The `corpus_coverage.csv` file documents every question and its indexed chunk count.

5. **No fabricated results.** All metric values are computed from actual retrieval
   runs. The results CSV files are written by the experiment code, not prefilled.

6. **Incremental saves.** Each condition saves its CSV every 10 questions. A session
   timeout preserves completed conditions.

---

## Troubleshooting Kaggle runs

**`git clone failed`**
- Check that `REPO_URL` in Cell 2 is correct and the repo is public
- Check that Internet access is enabled (Kaggle Settings → Internet → On)

**`ModuleNotFoundError: No module named 'adapters'`**
- This installs in Cell 1. If it fails, re-run Cell 1 manually.
- On rare Kaggle GPU images, `transformers` may be 5.x. Cell 1 handles this by
  force-reinstalling `transformers==4.51.3`. If it still fails, add this to Cell 1:
  ```python
  pip_install('transformers==4.51.3', '--force-reinstall', quiet=False)
  pip_install('adapters==1.2.0', '--force-reinstall', quiet=False)
  ```

**`RuntimeError: No internet access`**
- Enable internet: Kaggle → Settings (gear icon) → Internet → On
- You must enable it BEFORE starting the session

**`faiss-gpu` install fails**
- Cell 1 automatically falls back to `faiss-cpu`. This is fine — FAISS GPU only
  speeds up index search marginally for this corpus size.

**Index build runs out of disk space**
- Kaggle `/kaggle/working` has ~20 GB. The full index is ~1.2 GB. This should not
  be an issue unless other large files are already present.

**Condition D (ColBERT) runs out of GPU memory**
- ColBERT v2 needs ~4 GB VRAM. T4 has 15 GB, P100 has 16 GB — both are sufficient.
- If it OOMs anyway, reduce `CANDIDATE_K` from 100 to 50 in Cell 11 before running Cell 14.

**Session times out mid-run**
- Any condition that finished already has its CSV saved.
- Start a new session, re-run Cell 0 through Cell 10 (fast — index is already built),
  then run only the conditions that didn't complete.
