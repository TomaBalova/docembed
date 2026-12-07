# docembed

**Domain adaptation of an embedding model for technical documentation retrieval.**

Fine-tune `Qwen/Qwen3-Embedding-0.6B` on synthetic QA pairs generated from
open-source documentation (FastAPI, LangGraph, PyTorch, scikit-learn, pandas,
Hugging Face Transformers) and show measurable retrieval gains over
off-the-shelf baselines.

> **Status: Phase 1/6 — scaffolding + ingestion pipeline.**
> The phase plan and decisions log live in [docs/roadmap.md](docs/roadmap.md).

## Why

Off-the-shelf multilingual embedding models (bge-m3, e5-large) are strong
generalists, but technical-documentation retrieval has a domain shift:
API names, code snippets, version-specific behavior, and cross-lingual
questions (English docs, Russian queries) are exactly where they are weakest.
This project:

1. builds a documentation corpus from 6 OSS libraries (EN docs, permissive licenses);
2. generates synthetic QA training data with a local LLM (Ollama) — no API costs;
3. fine-tunes Qwen3-Embedding-0.6B with MultipleNegativesRankingLoss;
4. evaluates against baselines on a domain + Russian benchmark;
5. ships the fine-tuned weights to HF Hub and a reproducible training config.

Everything runs locally on one consumer GPU (RTX 3090, 24 GB).

## Pipeline

```
GitHub docs ──► ingestion (parse / chunk / dedupe) ──► chunks.jsonl
                                                        │
                                   local LLM (Ollama)  ▼
                    query synthesis + hard negatives ──► training pairs
                                                         │
                                   fine-tuning (MNRL) ──► HF Hub
                                                         │
                            benchmark (EN domain + RU) ──► A/B table
```

## Quickstart

```bash
make install      # or: pip install -e ".[dev]"
make ingest       # download docs, parse, chunk, dedupe -> data/raw/
make test         # unit tests
make smoke        # training-stack smoke test
```

## Results (filled in Phase 5–6)

| Model | Recall@10 (EN domain) | MRR@10 | nDCG@10 (EN domain) | Recall@10 (RU) |
|---|---|---|---|---|
| bge-m3 | – | – | – | – |
| Qwen3-Embedding-0.6B | – | – | – | – |
| multilingual-e5-large | – | – | – | – |
| **docembed (ours)** | – | – | – | – |

## Repository layout

```
configs/            ingestion + training configs
src/docembed/       package code
  ingestion/        download / parse / chunk / dedupe / pipeline
  training/         MNRL fine-tuning (Phase 3)
  evaluation/       benchmark + baselines (Phase 4–5)
scripts/            smoke test, helpers
tests/              unit tests
docs/roadmap.md     phase plan + decisions log
```

## License

Code: MIT. Base model weights: Apache-2.0 (inherited from Qwen3-Embedding-0.6B).
Fine-tuned weights and synthetic dataset: see model card / data card on HF Hub.
