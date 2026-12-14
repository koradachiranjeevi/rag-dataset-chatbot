"""Step 8: grounded answering pipeline (retrieve -> threshold gate -> LLM -> post-check)."""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Union

from . import config
from .data_loader import load_dataset
from .embeddings import Embedder
from .llm import GroqLLM
from .preprocessing import build_documents, clean_dataframe
from .retriever import Hit, Retriever
from .vector_store import VectorStore


@dataclass
class Answer:
    text: str
    grounded: bool                      # True when an answer was generated from retrieved context
    sources: List[Hit] = field(default_factory=list)


class RAGChatbot:
    def __init__(self, retriever: Retriever, llm: GroqLLM, report: Dict[str, int]):
        self.retriever = retriever
        self.llm = llm
        self.report = report            # dataset cleaning statistics

    @classmethod
    def from_source(cls, source: Union[str, Path, object] = config.DATA_PATH, filename: str = "",
                    index_dir: Path = config.INDEX_DIR) -> "RAGChatbot":
        df, report = clean_dataframe(load_dataset(source, filename))
        documents = build_documents(df)
        embedder = Embedder(config.EMBEDDING_MODEL)
        store = VectorStore.load_or_build(documents, embedder, index_dir)
        return cls(Retriever(embedder, store), GroqLLM(), report)

    def answer(self, question: str, top_k: int = config.TOP_K,
               threshold: float = config.SIMILARITY_THRESHOLD) -> Answer:
        question = question.strip()
        if not question:
            return Answer("Please type a question.", grounded=False)

        hits = self.retriever.retrieve(question, top_k, threshold)
        if not hits:  # weak retrieval -> refuse without calling the LLM at all
            return Answer(config.FALLBACK_MESSAGE, grounded=False)

        text = self.llm.generate(question, hits)
        if not text or config.FALLBACK_MESSAGE.lower().rstrip(".") in text.lower():
            return Answer(config.FALLBACK_MESSAGE, grounded=False, sources=hits)
        return Answer(text, grounded=True, sources=hits)
