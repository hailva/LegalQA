import json
import re
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

class HybridRetriever:
    def __init__(self, chunks_path):
        self.chunks = self._load_chunks(chunks_path)

        corpus = [self._tokenize(c['content']) for c in self.chunks]
        self.bm25 = BM25Okapi(corpus)

        self.embedder = SentenceTransformer('bkai-foundation-models/vietnamese-bi-encoder')

        texts = [c['content'] for c in self.chunks]
        self.chunk_embeddings = self.embedder.encode(
            texts, 
            show_progress_bar=True, 
            normalize_embeddings=True
        )

    def _load_chunks(self, path):
        chunks = []
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    chunks.append(json.loads(line.strip()))
        return chunks

    def _tokenize(self, text):
        return re.findall(r'\w+', text.lower())

    def _normalize_scores(self, scores):
        scores = np.array(scores, dtype=float)
        min_val = np.min(scores)
        max_val = np.max(scores)
        if max_val - min_val == 0:
            return np.zeros_like(scores)
        return (scores - min_val) / (max_val - min_val + 1e-8)

    def search(self, query, top_k=5, threshold=0.35):
        tokenized_query = self._tokenize(query)
        bm25_raw_scores = self.bm25.get_scores(tokenized_query)

        if np.max(bm25_raw_scores) > 0:
            bm25_norm_scores = (bm25_raw_scores - np.min(bm25_raw_scores)) / (np.max(bm25_raw_scores) - np.min(bm25_raw_scores) + 1e-8)
        else:
            bm25_norm_scores = np.zeros_like(bm25_raw_scores)

        query_embedding = self.embedder.encode(query, normalize_embeddings=True)
        
        dense_scores = np.dot(self.chunk_embeddings, query_embedding)

        hybrid_scores = 0.4 * bm25_norm_scores + 0.6 * dense_scores

        results = []
        for idx, score in enumerate(hybrid_scores):
            if score >= threshold and dense_scores[idx] > 0.3:
                results.append({
                    "chunk_id": self.chunks[idx]["chunk_id"],
                    "document_title": self.chunks[idx].get("document_title", ""),
                    "content": self.chunks[idx]["content"],
                    "citation": self.chunks[idx].get("citation", {}),
                    "score": float(score),
                    "bm25_score": float(bm25_norm_scores[idx]),
                    "dense_score": float(dense_scores[idx])
                })

        results = sorted(results, key=lambda x: x["score"], reverse=True)
        return results[:top_k]


if __name__ == "__main__":
    retriever = HybridRetriever(chunks_path="../data/processed/chunks.jsonl")
    query = "Điều kiện hưởng chế độ thai sản là gì?"
    hits = retriever.search(query, top_k=3)
    
    print(f"\n--- Kết quả tìm kiếm cho: '{query}' ---")
    for h in hits:
        print(f"[{h['chunk_id']}] Hybrid Score: {h['score']:.4f} (BM25: {h['bm25_score']:.2f}, Dense: {h['dense_score']:.2f})")
        print(f"Content: {h['content'][:100]}...\n")