"""Step 3: Sentence-Transformers embeddings (same model for documents and queries)."""
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer


class Embedder:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: List[str]) -> np.ndarray:
        """Return L2-normalised float32 vectors, so inner product == cosine similarity."""
        vectors = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False)
        return vectors.astype("float32")
