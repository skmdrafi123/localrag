from qdrant_client import QdrantClient, models
from qdrant_client.http.models import Distance, VectorParams, PointStruct
from backend.core.config import settings
from backend.core.embeddings import embedding_model
from tenacity import retry, stop_after_attempt, wait_fixed


class VectorStore:
    def __init__(self):
        self.client = QdrantClient(url=settings.QDRANT_URL)
        self.collection_name = settings.QDRANT_COLLECTION_NAME
        self.ensure_collection()

    @retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
    def ensure_collection(self):
        try:
            collection_info = self.client.get_collection(collection_name=self.collection_name)
            print(f"Collection '{self.collection_name}' already exists.")
        except Exception as e:
            print(f"Collection '{self.collection_name}' not found. Creating it.")
            self.client.recreate_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=embedding_model.model.get_sentence_embedding_dimension(),
                    distance=Distance.COSINE,
                ),
            )
            print(f"Collection '{self.collection_name}' created.")

    def upsert(self, texts: list[str], metadatas: list[dict], ids: list[str]):
        embeddings = embedding_model.get_embeddings(texts)
        points = [
            PointStruct(id=id, vector=vector.tolist(), payload=metadata)
            for id, vector, metadata in zip(ids, embeddings, metadatas)
        ]
        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True,
        )
        print(f"Upserted {len(points)} points to collection '{self.collection_name}'.")


    def search(self, query_text: str, top_k: int = 5):
        query_vector = embedding_model.get_embedding(query_text)
        search_result = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=top_k,
            with_payload=True,
        )
        return search_result


vector_store = VectorStore()
