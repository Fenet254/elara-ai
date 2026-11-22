import pickle

import chromadb
from chromadb.config import Settings
from sentence_transformers import CrossEncoder, SentenceTransformer

CHROMA_PATH = "data/processed/chroma_db"
BM25_PATH = "data/processed/bm25_index.pkl"


class HybridRetriever:
    def __init__(self):
        self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
        self.reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", max_length=256)
        client = chromadb.PersistentClient(path=CHROMA_PATH, settings=Settings(anonymized_telemetry=False))
        self.collection = client.get_collection("elara_knowledge")
        with open(BM25_PATH, "rb") as handle:
            data = pickle.load(handle)
        self.bm25 = data["bm25"]
        self.bm25_ids = data["ids"]
        self.bm25_texts = data["texts"]
        self.bm25_metadatas = data["metadatas"]

    def vector_search(self, query, top_k=8):
        embedding = self.embedder.encode([query], show_progress_bar=False).tolist()
        found = self.collection.query(query_embeddings=embedding, n_results=top_k)
        return [
            {"id": found["ids"][0][i], "text": found["documents"][0][i], "metadata": found["metadatas"][0][i]}
            for i in range(len(found["ids"][0]))
        ]

    def keyword_search(self, query, top_k=8):
        scores = self.bm25.get_scores(query.lower().split())
        order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        return [
            {"id": self.bm25_ids[i], "text": self.bm25_texts[i], "metadata": self.bm25_metadatas[i]}
            for i in order
            if scores[i] > 0
        ]

    def retrieve(self, query, top_k=5, category_filter=None):
        merged = {}
        for item in self.vector_search(query) + self.keyword_search(query):
            merged[item["id"]] = item
        candidates = list(merged.values())
        if category_filter:
            candidates = [c for c in candidates if c["metadata"].get("category") == category_filter]
        if not candidates:
            return []
        pairs = [(query, c["text"]) for c in candidates]
        scores = self.reranker.predict(pairs, batch_size=16, show_progress_bar=False)
        ranked = sorted(zip(candidates, scores), key=lambda pair: pair[1], reverse=True)
        return [item for item, _ in ranked[:top_k]]
