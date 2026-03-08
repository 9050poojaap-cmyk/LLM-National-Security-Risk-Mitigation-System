import networkx as nx
import numpy as np
from typing import List, Dict, Tuple
import json
from datetime import datetime, timedelta
import random

class ThreatIntelligenceGraph:
    """Graph-based analysis of disinformation spread and threat patterns"""
    
    def __init__(self):
        self.graph = nx.Graph()
        self.directed_graph = nx.DiGraph()
        
    def create_sample_network(self, num_nodes: int = 50) -> nx.Graph:
        """Create a sample disinformation network for demonstration"""
        # Create a scale-free network (common in social networks)
        G = nx.barabasi_albert_graph(num_nodes, 3)
        
        # Add node attributes
        for node in G.nodes():
            G.nodes[node].update({
                'node_type': random.choice(['user', 'bot', 'news_source', 'influencer']),
                'credibility_score': random.uniform(0, 1),
                'account_age': random.randint(1, 365*5),  # Days
                'follower_count': random.randint(100, 100000),
                'content_volume': random.randint(1, 1000)
            })
        
        # Add edge attributes (information flow)
        for edge in G.edges():
            G.edges[edge].update({
                'interaction_type': random.choice(['share', 'reply', 'mention', 'retweet']),
                'timestamp': datetime.now() - timedelta(days=random.randint(0, 30)),
                'content_similarity': random.uniform(0, 1)
            })
        
        self.graph = G
        return G
    
    def detect_communities(self) -> Dict:
        """Detect communities in the threat network"""
        try:
            communities = nx.community.greedy_modularity_communities(self.graph)
            
            community_info = {}
            for i, community in enumerate(communities):
                community_nodes = list(community)
                community_info[f'community_{i}'] = {
                    'nodes': community_nodes,
                    'size': len(community_nodes),
                    'avg_credibility': np.mean([
                        self.graph.nodes[node].get('credibility_score', 0.5) 
                        for node in community_nodes
                    ]),
                    'risk_level': self._assess_community_risk(community_nodes)
                }
            
            return community_info
            
        except Exception as e:
            print(f"Community detection failed: {e}")
            return {}
    
    def _assess_community_risk(self, nodes: List[int]) -> str:
        """Assess risk level of a community"""
        if not nodes:
            return "LOW"
        
        # Calculate risk based on node attributes
        avg_credibility = np.mean([
            self.graph.nodes[node].get('credibility_score', 0.5) 
            for node in nodes
        ])
        
        bot_ratio = sum(1 for node in nodes 
                       if self.graph.nodes[node].get('node_type') == 'bot') / len(nodes)
        
        high_volume_ratio = sum(1 for node in nodes 
                               if self.graph.nodes[node].get('content_volume', 0) > 500) / len(nodes)
        
        risk_score = (1 - avg_credibility) + bot_ratio + high_volume_ratio
        
        if risk_score > 2:
            return "HIGH"
        elif risk_score > 1:
            return "MEDIUM"
        else:
            return "LOW"
    
    def find_influential_nodes(self, top_k: int = 10) -> List[Dict]:
        """Find most influential nodes in the network"""
        # Calculate centrality measures
        centrality_measures = {
            'betweenness': nx.betweenness_centrality(self.graph),
            'degree': nx.degree_centrality(self.graph),
            'eigenvector': nx.eigenvector_centrality(self.graph, max_iter=1000),
            'pagerank': nx.pagerank(self.graph)
        }
        
        # Combine centrality scores
        combined_scores = {}
        for node in self.graph.nodes():
            combined_scores[node] = (
                centrality_measures['betweenness'].get(node, 0) * 0.3 +
                centrality_measures['degree'].get(node, 0) * 0.3 +
                centrality_measures['eigenvector'].get(node, 0) * 0.2 +
                centrality_measures['pagerank'].get(node, 0) * 0.2
            )
        
        # Get top influential nodes
        top_nodes = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        influential_nodes = []
        for node, score in top_nodes:
            node_info = self.graph.nodes[node].copy()
            node_info.update({
                'node_id': node,
                'influence_score': score,
                'risk_assessment': self._assess_node_risk(node)
            })
            influential_nodes.append(node_info)
        
        return influential_nodes
    
    def _assess_node_risk(self, node: int) -> str:
        """Assess individual node risk"""
        node_data = self.graph.nodes[node]
        
        risk_factors = 0
        if node_data.get('node_type') == 'bot':
            risk_factors += 2
        if node_data.get('credibility_score', 1) < 0.3:
            risk_factors += 2
        if node_data.get('content_volume', 0) > 800:
            risk_factors += 1
        if node_data.get('account_age', 365) < 30:
            risk_factors += 1
        
        if risk_factors >= 4:
            return "HIGH"
        elif risk_factors >= 2:
            return "MEDIUM"
        else:
            return "LOW"
    
    def trace_information_flow(self, source_node: int, max_depth: int = 3) -> Dict:
        """Trace how information spreads from a source node"""
        if source_node not in self.graph.nodes():
            return {"error": "Source node not found"}
        
        # Use BFS to trace information flow
        flow_tree = nx.bfs_tree(self.graph, source_node, depth_limit=max_depth)
        
        flow_info = {
            'source': source_node,
            'affected_nodes': list(flow_tree.nodes()),
            'spread_depth': max_depth,
            'total_reach': len(flow_tree.nodes()),
            'flow_paths': []
        }
        
        # Get paths from source to leaf nodes
        for node in flow_tree.nodes():
            if node != source_node:
                try:
                    path = nx.shortest_path(flow_tree, source_node, node)
                    flow_info['flow_paths'].append(path)
                except nx.NetworkXNoPath:
                    continue
        
        return flow_info
