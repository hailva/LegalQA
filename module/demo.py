import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from module.hybridSearch import HybridRetriever
from module.graph import LegalGraph

def main():
    retriever = HybridRetriever(chunks_path="data/processed/chunks.jsonl")
    legal_graph = LegalGraph()

    while True:
        print("-" * 50)
        query = input("Nhập câu hỏi pháp lý của bạn (hoặc gõ 'exit' để thoát): ")
        if query.strip().lower() == 'exit':
            break
            
        if not query.strip():
            continue

        search_results = retriever.search(query, top_k=3, threshold=0.0)
        
        if not search_results:
            print("Không tìm thấy điều luật nào phù hợp với từ khóa của bạn.")
            continue
            
        for i, res in enumerate(search_results, 1):
            print(f"\nTop {i}: {res['chunk_id']} (Score: {res['score']:.4f})")
            print(f"Nội dung: {res['content']}")
            
            current_node = res['chunk_id']
            related_nodes = legal_graph.get_related_nodes(current_node)
            
            if related_nodes:
                print(f"--> Các điều luật liên quan:")
                for rel in related_nodes:
                    print(f"    - Mối quan hệ ({rel['relationship']}): {rel['description']}")

if __name__ == "__main__":
    main()