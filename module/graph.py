import json
import os
import networkx as nx

class LegalGraph:
    def __init__(self):
        self.edges_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), '../data/processed/graph_edges.jsonl')
        )
        self.G = nx.DiGraph()
        self.load_graph()

    def load_graph(self):
        if not os.path.exists(self.edges_path):
            os.makedirs(os.path.dirname(self.edges_path), exist_ok=True)
            return

        with open(self.edges_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data = json.loads(line)
                    source = data.get('source')
                    target = data.get('target')
                    relationship = data.get('relationship', '')
                    description = data.get('description', '')
                    
                    if source and target:
                        self.G.add_edge(
                            source, 
                            target, 
                            relationship=relationship, 
                            description=description
                        )

    def get_related_nodes(self, node_id):
        related = []
        if not self.G.has_node(node_id):
            return related

        for neighbor in self.G.successors(node_id):
            edge_data = self.G.get_edge_data(node_id, neighbor)
            related.append({
                "node_id": neighbor,
                "relationship": edge_data.get("relationship", ""),
                "description": edge_data.get("description", "")
            })
            
        return related