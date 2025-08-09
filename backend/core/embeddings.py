import torch
from sentence_transformers import SentenceTransformer
from backend.core.config import settings


class EmbeddingModel:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingModel, cls).__new__(cls)
            # Check for CUDA availability and set device accordingly
            # For this project, we'll default to CPU for broader compatibility,
            # but you can uncomment the following lines to leverage a GPU.
            # device = "cuda" if torch.cuda.is_available() else "cpu"
            device = "cpu"
            print(f"Embedding model is using device: {device}")
            cls._instance.model = SentenceTransformer(
                settings.EMBEDDING_MODEL_NAME, device=device
            )
        return cls._instance

    def get_embedding(self, text: str):
        return self._instance.model.encode(text)

    def get_embeddings(self, texts: list[str]):
        return self._instance.model.encode(texts)


embedding_model = EmbeddingModel()
