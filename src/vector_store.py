"""Step 4: FAISS index with on-disk caching so embeddings are not regenerated on every run."""
import hashlib
from pathlib import Path
from typing import List, Tuple

import faiss
import numpy as np

from .embeddings import Embedder
from .preprocessing import Document


class VectorStore:
    def __init__(self, index: faiss.Index, documents: List[Document]):
        if index.ntotal != len(documents):
            raise ValueError("Index size does not match number of documents.")
        self.index = index
        self.documents = documents

    @staticmethod
    def _cache_key(documents: List[Document], model_name: str) -> str:
        payload = model_name + "\n" + "\n".join(d.text for d in documents)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]

    @classmethod
    def load_or_build(cls, documents: List[Document], embedder: Embedder, index_dir: Path) -> "VectorStore":
        index_dir.mkdir(parents=True, exist_ok=True)
        path = index_dir / f"index_{cls._cache_key(documents, embedder.model_name)}.faiss"
        if path.exists():
            return cls(faiss.read_index(str(path)), documents)
        vectors = embedder.encode([d.text for d in documents])
        index = faiss.IndexFlatIP(vectors.shape[1])  # inner product on normalised vectors = cosine
        index.add(vectors)
        faiss.write_index(index, str(path))
        return cls(index, documents)

    def search(self, query_vector: np.ndarray, k: int) -> List[Tuple[Document, float]]:
        k = max(1, min(k, self.index.ntotal))
        scores, ids = self.index.search(query_vector.reshape(1, -1), k)
        return [(self.documents[i], float(s)) for s, i in zip(scores[0], ids[0]) if i != -1]
