# RAG-Based Dataset Chatbot

A Retrieval-Augmented Generation chatbot that answers **only** from a supplied FAQ dataset. If the answer is not in the data, it replies:
**"I could not find this information in the provided dataset."**

## Features
- CSV/JSON loading with cleaning (empty rows, duplicates, whitespace)
- One record = one searchable document, with a source id kept for citations
- Sentence-Transformers embeddings (`all-MiniLM-L6-v2`) + FAISS cosine search, index cached on disk
- Top-k retrieval **plus a similarity threshold** — weak matches never reach the LLM
- Groq-hosted open-weight LLM (`llama-3.1-8b-instant`) with a strict "context only" prompt, temperature 0, and token streaming
- FastAPI backend (`server.py`) loading the embedding model and FAISS index once at startup
- Plain HTML/CSS/JS ChatGPT/Claude-style UI (`web/`): animated welcome screen, suggestion cards, SSE token streaming, safe markdown rendering, collapsible sources, settings gear menu, and clear chat
- Automated evaluation script (`evaluate.py`) and API/unit test suite (`pytest`)

## Architecture
```
Browser (web/index.html + style.css + script.js)
   |
   |  POST /api/chat/stream (SSE)
   v
FastAPI (server.py) -> Embedding model -> FAISS top-k -> Threshold gate --(nothing relevant)--> Exact fallback message
                                                               |
                                                      Context + question -> Groq LLM (stream=True) -> Streamed answer
```
Two layers protect against hallucination: (1) the threshold gate refuses without calling the LLM, (2) the prompt forbids outside knowledge, and any "not found" reply is normalised to the exact required sentence.

## Project structure
```
server.py             FastAPI backend (lifespan index load, REST + SSE streaming)
web/                  Plain HTML/CSS/JS frontend (index.html, style.css, script.js)
evaluate.py           Runs the 15 test questions and writes test_report.md
src/                  config, data_loader, preprocessing, embeddings, vector_store, retriever, llm, chatbot
data/college_faq.csv  Source dataset (40 FAQ records; data/build_dataset.py regenerates it)
tests/                Unit tests for preprocessing and FastAPI endpoints
```

## API Endpoints
| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | Serves `web/index.html` |
| `GET` | `/api/health` | Returns `{"status": "ok", "records": N, "model": "..."}` |
| `POST` | `/api/chat` | Non-streaming grounded answer with `sources` and `latency_ms` |
| `POST` | `/api/chat/stream` | Server-Sent Events (`sources`, `token`, `done`, `error`) |

## Setup
```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then paste your key from https://console.groq.com/keys
```

## Run
```bash
uvicorn server:app --reload       # then open http://127.0.0.1:8000
python evaluate.py --retrieval-only   # check retrieval scores, no API key needed
python evaluate.py                # full test run -> test_report.md
pytest                            # unit and API tests
```
The first run downloads the embedding model (~90 MB) and builds `storage/index_*.faiss`; later runs reuse it.

## Environment variables
| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | – | Groq credentials (required, never commit) |
| `GROQ_MODEL` | `llama-3.1-8b-instant` | Any chat model available in your Groq account |
| `TOP_K` | 3 | Records retrieved per question |
| `SIMILARITY_THRESHOLD` | 0.35 | Minimum cosine similarity to use a record |

## Sample questions
| Question | Expected behaviour |
|---|---|
| What courses are available? | Lists B.Tech, M.Tech, MBA, MCA |
| Which programs can students study? | Same answer (paraphrase) |
| Does the institution help students find jobs? | Placement-cell answer |
| What scholarships are available? | Fallback sentence |
| What is the hostel fee? | Fallback sentence (hostel exists, fee is not in the data) |
| What is the weather today? | Fallback sentence |

## Tuning the threshold
Run `python evaluate.py --retrieval-only`. Pick a value that is below the scores of in-dataset questions and above the scores of out-of-dataset ones. Questions that are *related* to the data but unanswerable (e.g. hostel fee) can pass the threshold; the prompt rule is what makes the LLM refuse them.

## Limitations
Each question is answered independently (chat history is displayed in the browser but not sent to the LLM), so follow-ups like "and its fee?" need the topic repeated. This keeps answers strictly grounded.

## Screenshots
Add to `screenshots/`: welcome home screen, a factual answer, a paraphrased answer, an out-of-dataset fallback, and expanded sources.
