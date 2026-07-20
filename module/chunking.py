import json
import os

def run_chunking():
    base_dir = os.path.dirname(__file__)
    raw_path = os.path.abspath(os.path.join(base_dir, '../data/raw/demo_data.json'))
    processed_dir = os.path.abspath(os.path.join(base_dir, '../data/processed'))
    chunks_path = os.path.join(processed_dir, 'chunks.jsonl')
    
    os.makedirs(processed_dir, exist_ok=True)
    
    if not os.path.exists(raw_path):
        print(f"Không tìm thấy file dữ liệu thô tại: {raw_path}")
        return
        
    with open(raw_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    chunks = []
    for doc_idx, doc in enumerate(data):
        content = doc.get('content', '')
        paragraphs = [p.strip() for p in content.split('\n') if p.strip()]
        
        for p_idx, para in enumerate(paragraphs):
            chunk_id = f"doc_{doc_idx}_chunk_{p_idx}"
            chunks.append({
                "chunk_id": chunk_id,
                "content": para,
                "metadata": {"doc_index": doc_idx}
            })
            
    with open(chunks_path, 'w', encoding='utf-8') as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + '\n')
            
    print(f"Đã xử lý xong phân mảnh văn bản. Kết quả lưu tại: {chunks_path}")

if __name__ == "__main__":
    run_chunking()