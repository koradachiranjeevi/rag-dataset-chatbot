"""Step 5: top-k semantic retrieval with a similarity threshold."""
from dataclasses import dataclass
from typing import List

from .embeddings import Embedder
from .preprocessing import Document
from .vector_store import VectorStore


@dataclass
class Hit:
    document: Document
    score: float


class Retriever:
    def __init__(self, embedder: Embedder, store: VectorStore):
        self.embedder = embedder
        self.store = store

    def retrieve(self, question: str, top_k: int, threshold: float) -> List[Hit]:
        """Return up to top_k records whose cosine similarity >= threshold (best first)."""
        vector = self.embedder.encode([question])[0]
        results = self.store.search(vector, top_k)
        return [Hit(doc, score) for doc, score in results if score >= threshold]

    def retrieve_raw(self, question: str, top_k: int) -> List[Hit]:
        """Top-k without thresholding (used for threshold tuning / evaluation)."""
        vector = self.embedder.encode([question])[0]
        return [Hit(d, s) for d, s in self.store.search(vector, top_k)]
