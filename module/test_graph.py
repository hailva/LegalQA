import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from module.graph import LegalGraph

def check_graph():
    graph = LegalGraph()
    
    num_nodes = graph.G.number_of_nodes()
    num_edges = graph.G.number_of_edges()
    
    print(f"-> Thư mục chứa file dữ liệu: {graph.edges_path}")
    print(f"-> Số lượng nút hiện tại: {num_nodes}")
    print(f"-> Số lượng cạnh hiện tại: {num_edges}")
    
    if num_edges == 0:
        print("Đồ thị rỗng.")
        return

    print("Đồ thị đã khởi tạo.")
    
    if num_nodes > 0:
        test_node = list(graph.G.nodes())[0]
        print(f"\nChạy thử hàm lấy liên quan của nút '{test_node}':")
        related = graph.get_related_nodes(test_node)
        
        for item in related:
            print(f"  - Kết nối với: {item['node_id']}")
            print(f"    Quan hệ: {item['relationship']}")
            print(f"    Mô tả: {item['description']}")

if __name__ == "__main__":
    check_graph()