# DocOps: an LLMOps RAG assistant on Databricks

A RAG assistant over the MLflow docs, built on **Databricks Free Edition** with a
production-style workflow: automated data pipeline, evaluation-gated releases,
CI/CD, and a deployed app.

![App screenshot](docs/app.png)

## Architecture
GitHub → (Actions: tests, bundle deploy) → Databricks Job:
`ingest → chunk → sync AI Search index → evaluate (release gate)` → Streamlit App

| Layer | Implementation |
|---|---|
| Bronze | MLflow docs from GitHub, stored as a Delta table |
| Silver | Cleaned MDX, heading-aware chunks (3.5k chunks) |
| Retrieval | Databricks AI Search (delta-sync index, managed embeddings) |
| Generation | Llama 3.3 70B with a scope guard and grounded prompt |
| Observability | MLflow tracing on every request |
| Evaluation | MLflow GenAI scorers: correctness, relevance, groundedness, custom refusal check |
| CI/CD | GitHub Actions (pytest, Databricks Asset Bundles) |
| Serving | Databricks App (Streamlit) |

## Evaluation story
| Run | Correctness | Notes |
|---|---|---|
| Baseline | 0.50 | Model answered off-topic questions from its own knowledge |
| + scope guard | 0.60 | Prompt rules were ignored, so a code-level guard was added |
| + data and eval fixes | 0.90 | Stripped leaked JSX tags from chunks and corrected over-strict expected answers |

The release gate fails the pipeline if correctness < 0.80, refusals are wrong,
or answer relevance/groundedness < 0.85.

## Limitations
- The evaluation set is small (10 questions). It is a regression gate, not a benchmark.
- LLM judges vary between runs, so the thresholds include some margin.
- Free Edition: serverless only, quota limits, and the app is not kept public.

## Repo layout
`src/docops` (library) · `notebooks` (pipeline steps) · `eval` (test questions) ·
`tests` · `app.py` · `databricks.yml` (job definition) · `.github/workflows`
