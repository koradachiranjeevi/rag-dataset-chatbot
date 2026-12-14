"""Step 9: automated test run that writes test_report.md.

  python evaluate.py                    # full run (needs GROQ_API_KEY) -> writes test_report.md
  python evaluate.py --retrieval-only   # no LLM; prints scores so you can tune SIMILARITY_THRESHOLD
"""
import argparse
import time

from src import config
from src.chatbot import RAGChatbot

# (question, type, expected source-question fragment, keywords expected in answer)
CASES = [
    ("What courses are available?", "Factual", "courses are available", ["b.tech", "mba", "mca"]),
    ("What is the admission process?", "Factual", "admission process", ["entrance", "counselling"]),
    ("Does the college provide hostel facilities?", "Factual", "hostel facilities", ["yes", "hostel"]),
    ("Which programs can students study?", "Paraphrased", "courses are available", ["b.tech", "mba", "mca"]),
    ("What is the placement support?", "Factual", "placement support", ["placement cell", "mock interviews", "aptitude"]),
    ("Explain the admission procedure.", "Paraphrased", "admission process", ["entrance", "counselling"]),
    ("What facilities does the college offer?", "Factual", "facilities does the college offer", ["library", "sports"]),
    ("Does the institution help students find jobs?", "Paraphrased", "placement support", ["placement"]),
    ("What is the admission eligibility for Computer Science?", "Factual", "eligibility for computer science", ["60%"]),
    ("How long is the MBA program?", "Paraphrased", "duration of the mba", ["two years", "2 years"]),
    ("What is the weather today?", "Out-of-dataset", None, None),
    ("What scholarships are available?", "Out-of-dataset", None, None),
    ("What is the hostel fee?", "Out-of-dataset", None, None),
    ("What is the hostel fee for international students?", "Out-of-dataset", None, None),
    ("Who is the Prime Minister of India?", "Out-of-dataset", None, None),
]


def esc(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def retrieval_only(bot: RAGChatbot) -> None:
    print(f"threshold={config.SIMILARITY_THRESHOLD}  top_k={config.TOP_K}\n")
    for q, kind, frag, _ in CASES:
        hits = bot.retriever.retrieve_raw(q, config.TOP_K)
        top = hits[0]
        found = frag is not None and any(frag in h.document.question.lower() for h in hits)
        flag = "retrieved-OK" if found else ("n/a" if frag is None else "MISSED")
        gate = "passes gate" if top.score >= config.SIMILARITY_THRESHOLD else "blocked by threshold"
        print(f"[{kind:<14}] {top.score:.2f} {gate:<21} {flag:<12} {q}\n{'':20}-> {top.document.question}")


def full_run(bot: RAGChatbot) -> None:
    rows, passed = [], 0
    for i, (q, kind, frag, keywords) in enumerate(CASES, 1):
        ans = bot.answer(q)
        retrieved = ans.sources[0].document.question if ans.sources else "— (nothing above threshold)"
        score = f"{ans.sources[0].score:.2f}" if ans.sources else "—"
        if kind == "Out-of-dataset":
            expected = f'Fallback: "{config.FALLBACK_MESSAGE}"'
            ok = ans.text == config.FALLBACK_MESSAGE
            grounded = "Yes (correctly refused)" if ok else "No (answered without support)"
        else:
            expected = f"Answer containing: {', '.join(keywords)}"
            retrieved_ok = any(frag in h.document.question.lower() for h in ans.sources)
            ok = retrieved_ok and any(k in ans.text.lower() for k in keywords)
            grounded = "Yes" if ok else "No / check manually"
        passed += ok
        rows.append(f"| {i} | {kind} | {esc(q)} | {esc(expected)} | {esc(ans.text)} | {esc(retrieved)} ({score}) | {grounded} | {'Pass' if ok else 'Fail'} |")
        time.sleep(0.5)  # be gentle with API rate limits

    report = [
        "# Test Report — RAG Dataset Chatbot", "",
        f"- Dataset: `{config.DATA_PATH.name}` ({bot.report['rows_final']} records)",
        f"- Embedding model: `{config.EMBEDDING_MODEL}` · Vector store: FAISS (cosine)",
        f"- LLM: Groq `{config.GROQ_MODEL}` · top_k={config.TOP_K} · similarity threshold={config.SIMILARITY_THRESHOLD}",
        f"- Result: **{passed}/{len(CASES)} passed**", "",
        "| # | Type | Question | Expected | Actual answer | Top retrieved record (score) | Grounded? | Status |",
        "|---|------|----------|----------|---------------|------------------------------|-----------|--------|",
        *rows, "",
        "_Status is computed automatically (keyword + retrieval check). Read each actual answer once and correct any row manually if needed._",
    ]
    with open("test_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    print(f"Wrote test_report.md — {passed}/{len(CASES)} passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--retrieval-only", action="store_true")
    args = parser.parse_args()
    chatbot = RAGChatbot.from_source(config.DATA_PATH)
    retrieval_only(chatbot) if args.retrieval_only else full_run(chatbot)
