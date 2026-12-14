# Final Prompt (paste into Claude Code / Cursor / any AI coding assistant)

You are a senior AI engineer at an MNC mentoring a fresher. Build a production-quality **RAG-Based Dataset Chatbot** for a hiring assignment. Work module by module and verify each module before moving on.

## Requirements
- Stack: Python 3.10+, Pandas, Sentence Transformers (`all-MiniLM-L6-v2`), FAISS (cosine via normalised inner product), Groq API (`llama-3.1-8b-instant`), Streamlit.
- Dataset: a College FAQ CSV with `category, question, answer` (40+ records). It must contain NO scholarship information, NO hostel fee and NO international-student information, so out-of-dataset tests are genuine.
- Pipeline: load CSV/JSON -> clean (strip, drop empty and duplicate rows) -> one record = one document `Category: X. Question: Q Answer: A` with a source id -> embed -> FAISS index cached on disk (hash of texts + model name) -> retrieve top-k (default 3) -> **similarity threshold (default 0.35) rejects weak matches before the LLM is called** -> Groq call with temperature 0 -> post-check.
- Grounding prompt must say: "Answer using only the retrieved context. If the context does not contain the answer, say: 'I could not find this information in the provided dataset.' Do not invent facts." Normalise any refusal to that exact sentence.
- API key only from environment / `.env`; handle API failures with a clear error; never commit secrets.
- Streamlit UI: title, chat input, history, clear chat, spinner, error messages, sidebar sliders for top-k and threshold, retrieved sources with similarity scores, optional upload of own CSV/JSON.
- Structure: `app.py`, `evaluate.py`, `src/{config,data_loader,preprocessing,embeddings,vector_store,retriever,llm,chatbot}.py`, `data/`, `tests/`, `requirements.txt`, `.env.example`, `.gitignore`, `README.md`, `test_report.md`.

## Testing
- `evaluate.py` runs at least 10 questions (factual, paraphrased, out-of-dataset) and writes `test_report.md` with columns: question, expected, actual, retrieved record + score, grounded?, status. Add a `--retrieval-only` mode for tuning the threshold without an API key.
- Include unit tests for cleaning and document building.

## Deliverables
Dataset, source code, requirements.txt, README (overview, features, stack, install, env vars, run steps, sample questions), screenshots (home, factual, paraphrased, fallback, sources), test report, GitHub-ready repo.

## Rules
Do not answer from LLM general knowledge. Keep code typed, commented where non-obvious, and simple. After each module, show how to verify it.
