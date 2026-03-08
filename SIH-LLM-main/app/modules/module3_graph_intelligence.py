#!/usr/bin/env python3
"""
Module 3: Graph-Based Threat Intelligence and Monitoring
National Cyber Defense Shield - Network Analysis System
"""

import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Set
from datetime import datetime, timedelta
import json
from collections import defaultdict, Counter
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

class GraphThreatIntelligence:
    """Graph-based threat intelligence and monitoring system"""
    
    def __init__(self):
        self.graph = nx.DiGraph()
        self.node_attributes = {}
        self.edge_attributes = {}
        self.threat_clusters = {}
        self.bot_networks = {}
        self.influence_scores = {}
        self.coordination_detector = CoordinationDetector()
        self.amplification_analyzer = AmplificationAnalyzer()
        
    def add_content_node(self, content_id: str, content_data: Dict) -> None:
        """Add content node to the threat graph"""
        self.graph.add_node(content_id, **content_data)
        self.node_attributes[content_id] = content_data
        
    def add_user_node(self, user_id: str, user_data: Dict) -> None:
        """Add user node to the threat graph"""
        self.graph.add_node(user_id, **user_data)
        self.node_attributes[user_id] = user_data
        
    def add_interaction_edge(self, source: str, target: str, interaction_data: Dict) -> None:
        """Add interaction edge between nodes"""
        self.graph.add_edge(source, target, **interaction_data)
        self.edge_attributes[(source, target)] = interaction_data
        
    def analyze_threat_network(self) -> Dict:
        """Comprehensive threat network analysis"""
        analysis = {
            'network_statistics': self._calculate_network_statistics(),
            'threat_clusters': self._detect_threat_clusters(),
            'bot_networks': self._detect_bot_networks(),
            'influence_analysis': self._analyze_influence(),
            'coordination_detection': self._detect_coordination(),
            'amplification_patterns': self._analyze_amplification(),
            'risk_assessment': self._assess_network_risk(),
            'timestamp': datetime.now().isoformat()
        }
        
        return analysis
    
    def _calculate_network_statistics(self) -> Dict:
        """Calculate basic network statistics"""
        stats = {
            'total_nodes': self.graph.number_of_nodes(),
            'total_edges': self.graph.number_of_edges(),
            'density': nx.density(self.graph),
            'average_clustering': nx.average_clustering(self.graph.to_undirected()),
            'connected_components': nx.number_weakly_connected_components(self.graph),
            'strongly_connected_components': nx.number_strongly_connected_components(self.graph)
        }
        
        # Calculate degree statistics
        degrees = dict(self.graph.degree())
        if degrees:
            stats['average_degree'] = np.mean(list(degrees.values()))
            stats['max_degree'] = max(degrees.values())
            stats['degree_distribution'] = dict(Counter(degrees.values()))
        
        return stats
    
    def _detect_threat_clusters(self) -> Dict:
        """Detect threat clusters using community detection"""
        clusters = {}
        
        try:
            # Convert to undirected for community detection
            undirected_graph = self.graph.to_undirected()
            
            # Use Louvain community detection
            communities = nx.community.louvain_communities(undirected_graph)
            
            for i, community in enumerate(communities):
                cluster_id = f"cluster_{i}"
                cluster_nodes = list(community)
                
                # Analyze cluster characteristics
                cluster_analysis = self._analyze_cluster(cluster_nodes)
                
                clusters[cluster_id] = {
                    'nodes': cluster_nodes,
                    'size': len(cluster_nodes),
                    'threat_score': cluster_analysis['threat_score'],
                    'cluster_type': cluster_analysis['cluster_type'],
                    'risk_level': cluster_analysis['risk_level'],
                    'characteristics': cluster_analysis['characteristics']
                }
                
        except Exception as e:
            print(f"Cluster detection failed: {e}")
        
        return clusters
    
    def _analyze_cluster(self, cluster_nodes: List[str]) -> Dict:
        """Analyze individual cluster characteristics"""
        analysis = {
            'threat_score': 0.0,
            'cluster_type': 'unknown',
            'risk_level': 'low',
            'characteristics': []
        }
        
        # Analyze node types in cluster
        node_types = defaultdict(int)
        ai_scores = []
        bot_scores = []
        
        for node in cluster_nodes:
            if node in self.node_attributes:
                attrs = self.node_attributes[node]
                node_type = attrs.get('type', 'unknown')
                node_types[node_type] += 1
                
                if 'ai_score' in attrs:
                    ai_scores.append(attrs['ai_score'])
                if 'bot_score' in attrs:
                    bot_scores.append(attrs['bot_score'])
        
        # Determine cluster type
        if node_types['bot'] > len(cluster_nodes) * 0.7:
            analysis['cluster_type'] = 'bot_network'
            analysis['threat_score'] += 0.8
        elif node_types['ai_content'] > len(cluster_nodes) * 0.5:
            analysis['cluster_type'] = 'ai_content_cluster'
            analysis['threat_score'] += 0.6
        elif node_types['suspicious'] > len(cluster_nodes) * 0.3:
            analysis['cluster_type'] = 'suspicious_cluster'
            analysis['threat_score'] += 0.4
        
        # Calculate average AI and bot scores
        if ai_scores:
            avg_ai_score = np.mean(ai_scores)
            analysis['threat_score'] += avg_ai_score * 0.3
            analysis['characteristics'].append(f"Average AI score: {avg_ai_score:.2f}")
        
        if bot_scores:
            avg_bot_score = np.mean(bot_scores)
            analysis['threat_score'] += avg_bot_score * 0.3
            analysis['characteristics'].append(f"Average bot score: {avg_bot_score:.2f}")
        
        # Determine risk level
        if analysis['threat_score'] > 0.7:
            analysis['risk_level'] = 'high'
        elif analysis['threat_score'] > 0.4:
            analysis['risk_level'] = 'medium'
        else:
            analysis['risk_level'] = 'low'
        
        return analysis
    
    def _detect_bot_networks(self) -> Dict:
        """Detect bot networks using behavioral analysis"""
        bot_networks = {}
        
        # Identify potential bots based on node attributes
        potential_bots = []
        for node, attrs in self.node_attributes.items():
            if attrs.get('type') == 'user':
                bot_score = self._calculate_bot_score(node, attrs)
                if bot_score > 0.5:
                    potential_bots.append((node, bot_score))
        
        # Group bots into networks
        bot_networks = self._group_bot_networks(potential_bots)
        
        return bot_networks
    
    def _calculate_bot_score(self, node: str, attrs: Dict) -> float:
        """Calculate bot probability score for a node"""
        score = 0.0
        
        # Account age analysis
        account_age = attrs.get('account_age_days', 0)
        if account_age < 30:
            score += 0.3
        
        # Posting frequency analysis
        posts_per_day = attrs.get('posts_per_day', 0)
        if posts_per_day > 50:
            score += 0.3
        
        # Engagement pattern analysis
        engagement_ratio = attrs.get('engagement_ratio', 0)
        if engagement_ratio < 0.1:  # Low engagement ratio
            score += 0.2
        
        # Network behavior analysis
        neighbors = list(self.graph.neighbors(node))
        if len(neighbors) > 1000:  # Too many connections
            score += 0.2
        
        return min(score, 1.0)
    
    def _group_bot_networks(self, potential_bots: List[Tuple]) -> Dict:
        """Group potential bots into networks"""
        bot_networks = {}
        
        # Simple grouping based on connectivity
        processed = set()
        network_id = 0
        
        for bot_node, bot_score in potential_bots:
            if bot_node in processed:
                continue
            
            network_nodes = [bot_node]
            processed.add(bot_node)
            
            # Find connected bots
            for other_bot, other_score in potential_bots:
                if other_bot in processed:
                    continue
                
                # Check if bots are connected
                if self.graph.has_edge(bot_node, other_bot) or self.graph.has_edge(other_bot, bot_node):
                    network_nodes.append(other_bot)
                    processed.add(other_bot)
            
            if len(network_nodes) > 1:  # Only include networks with multiple bots
                network_id += 1
                bot_networks[f"bot_network_{network_id}"] = {
                    'nodes': network_nodes,
                    'size': len(network_nodes),
                    'average_bot_score': np.mean([score for _, score in potential_bots if _ in network_nodes]),
                    'risk_level': 'high' if len(network_nodes) > 10 else 'medium'
                }
        
        return bot_networks
    
    def _analyze_influence(self) -> Dict:
        """Analyze influence patterns in the network"""
        influence_analysis = {
            'top_influencers': [],
            'influence_distribution': {},
            'influence_clusters': {},
            'viral_potential': {}
        }
        
        try:
            # Calculate PageRank scores
            pagerank_scores = nx.pagerank(self.graph)
            
            # Calculate betweenness centrality
            betweenness_scores = nx.betweenness_centrality(self.graph)
            
            # Calculate eigenvector centrality
            eigenvector_scores = nx.eigenvector_centrality(self.graph, max_iter=1000)
            
            # Combine influence metrics
            for node in self.graph.nodes():
                influence_score = (
                    pagerank_scores.get(node, 0) * 0.4 +
                    betweenness_scores.get(node, 0) * 0.3 +
                    eigenvector_scores.get(node, 0) * 0.3
                )
                
                influence_analysis['influence_distribution'][node] = influence_score
            
            # Get top influencers
            top_influencers = sorted(
                influence_analysis['influence_distribution'].items(),
                key=lambda x: x[1],
                reverse=True
            )[:20]
            
            influence_analysis['top_influencers'] = [
                {
                    'node': node,
                    'influence_score': score,
                    'node_type': self.node_attributes.get(node, {}).get('type', 'unknown'),
                    'risk_level': self._assess_node_risk(node, score)
                }
                for node, score in top_influencers
            ]
            
        except Exception as e:
            print(f"Influence analysis failed: {e}")
        
        return influence_analysis
    
    def _assess_node_risk(self, node: str, influence_score: float) -> str:
        """Assess risk level for a node"""
        attrs = self.node_attributes.get(node, {})
        
        # High risk if high influence + suspicious attributes
        if influence_score > 0.1:
            if attrs.get('type') == 'bot' or attrs.get('ai_score', 0) > 0.7:
                return 'high'
            elif attrs.get('suspicious', False):
                return 'medium'
        
        return 'low'
    
    def _detect_coordination(self) -> Dict:
        """Detect coordinated activities"""
        return self.coordination_detector.detect_coordination(self.graph, self.node_attributes)
    
    def _analyze_amplification(self) -> Dict:
        """Analyze content amplification patterns"""
        return self.amplification_analyzer.analyze_amplification(self.graph, self.node_attributes)
    
    def _assess_network_risk(self) -> Dict:
        """Assess overall network risk"""
        risk_assessment = {
            'overall_risk': 'low',
            'risk_factors': [],
            'threat_level': 0.0,
            'recommendations': []
        }
        
        # Analyze threat clusters
        clusters = self._detect_threat_clusters()
        high_risk_clusters = sum(1 for c in clusters.values() if c['risk_level'] == 'high')
        
        if high_risk_clusters > 5:
            risk_assessment['risk_factors'].append(f"{high_risk_clusters} high-risk clusters detected")
            risk_assessment['threat_level'] += 0.3
        
        # Analyze bot networks
        bot_networks = self._detect_bot_networks()
        large_bot_networks = sum(1 for b in bot_networks.values() if b['size'] > 10)
        
        if large_bot_networks > 0:
            risk_assessment['risk_factors'].append(f"{large_bot_networks} large bot networks detected")
            risk_assessment['threat_level'] += 0.4
        
        # Analyze influence patterns
        influence_analysis = self._analyze_influence()
        high_influence_bots = sum(1 for inf in influence_analysis['top_influencers'] 
                                if inf['node_type'] == 'bot' and inf['influence_score'] > 0.1)
        
        if high_influence_bots > 0:
            risk_assessment['risk_factors'].append(f"{high_influence_bots} high-influence bots detected")
            risk_assessment['threat_level'] += 0.3
        
        # Determine overall risk
        if risk_assessment['threat_level'] > 0.7:
            risk_assessment['overall_risk'] = 'critical'
            risk_assessment['recommendations'].append("Immediate intervention required")
        elif risk_assessment['threat_level'] > 0.4:
            risk_assessment['overall_risk'] = 'high'
            risk_assessment['recommendations'].append("Enhanced monitoring recommended")
        elif risk_assessment['threat_level'] > 0.2:
            risk_assessment['overall_risk'] = 'medium'
            risk_assessment['recommendations'].append("Regular monitoring sufficient")
        else:
            risk_assessment['recommendations'].append("Continue normal monitoring")
        
        return risk_assessment

class CoordinationDetector:
    """Detect coordinated activities in the network"""
    
    def detect_coordination(self, graph: nx.DiGraph, node_attributes: Dict) -> Dict:
        """Detect coordinated activities"""
        coordination_analysis = {
            'coordinated_groups': [],
            'coordination_patterns': [],
            'synchronization_score': 0.0,
            'risk_level': 'low'
        }
        
        # Detect synchronized posting
        sync_groups = self._detect_synchronized_posting(graph, node_attributes)
        coordination_analysis['coordinated_groups'].extend(sync_groups)
        
        # Detect amplification patterns
        amp_groups = self._detect_amplification_groups(graph, node_attributes)
        coordination_analysis['coordinated_groups'].extend(amp_groups)
        
        # Calculate synchronization score
        if coordination_analysis['coordinated_groups']:
            coordination_analysis['synchronization_score'] = min(
                len(coordination_analysis['coordinated_groups']) / 10, 1.0
            )
        
        # Determine risk level
        if coordination_analysis['synchronization_score'] > 0.7:
            coordination_analysis['risk_level'] = 'high'
        elif coordination_analysis['synchronization_score'] > 0.4:
            coordination_analysis['risk_level'] = 'medium'
        
        return coordination_analysis
    
    def _detect_synchronized_posting(self, graph: nx.DiGraph, node_attributes: Dict) -> List[Dict]:
        """Detect synchronized posting patterns"""
        sync_groups = []
        
        # Group nodes by posting time
        time_groups = defaultdict(list)
        for node, attrs in node_attributes.items():
            if 'posting_time' in attrs:
                time_key = attrs['posting_time'][:10]  # Group by day
                time_groups[time_key].append(node)
        
        # Find groups with suspicious synchronization
        for time_key, nodes in time_groups.items():
            if len(nodes) > 5:  # Suspicious if many nodes post on same day
                sync_groups.append({
                    'type': 'synchronized_posting',
                    'nodes': nodes,
                    'time_period': time_key,
                    'size': len(nodes),
                    'risk_level': 'high' if len(nodes) > 20 else 'medium'
                })
        
        return sync_groups
    
    def _detect_amplification_groups(self, graph: nx.DiGraph, node_attributes: Dict) -> List[Dict]:
        """Detect amplification groups"""
        amp_groups = []
        
        # Find nodes that amplify the same content
        content_amplifiers = defaultdict(list)
        for node, attrs in node_attributes.items():
            if 'amplified_content' in attrs:
                content_id = attrs['amplified_content']
                content_amplifiers[content_id].append(node)
        
        # Identify suspicious amplification groups
        for content_id, amplifiers in content_amplifiers.items():
            if len(amplifiers) > 3:  # Suspicious if many nodes amplify same content
                amp_groups.append({
                    'type': 'amplification_group',
                    'nodes': amplifiers,
                    'content_id': content_id,
                    'size': len(amplifiers),
                    'risk_level': 'high' if len(amplifiers) > 10 else 'medium'
                })
        
        return amp_groups

class AmplificationAnalyzer:
    """Analyze content amplification patterns"""
    
    def analyze_amplification(self, graph: nx.DiGraph, node_attributes: Dict) -> Dict:
        """Analyze amplification patterns"""
        amplification_analysis = {
            'viral_content': [],
            'amplification_networks': [],
            'amplification_velocity': {},
            'risk_assessment': 'low'
        }
        
        # Identify viral content
        viral_content = self._identify_viral_content(graph, node_attributes)
        amplification_analysis['viral_content'] = viral_content
        
        # Analyze amplification networks
        amp_networks = self._analyze_amplification_networks(graph, node_attributes)
        amplification_analysis['amplification_networks'] = amp_networks
        
        # Calculate amplification velocity
        velocity = self._calculate_amplification_velocity(graph, node_attributes)
        amplification_analysis['amplification_velocity'] = velocity
        
        # Assess risk
        if len(viral_content) > 5 or len(amp_networks) > 3:
            amplification_analysis['risk_assessment'] = 'high'
        elif len(viral_content) > 2 or len(amp_networks) > 1:
            amplification_analysis['risk_assessment'] = 'medium'
        
        return amplification_analysis
    
    def _identify_viral_content(self, graph: nx.DiGraph, node_attributes: Dict) -> List[Dict]:
        """Identify viral content"""
        viral_content = []
        
        for node, attrs in node_attributes.items():
            if attrs.get('type') == 'content':
                shares = attrs.get('shares', 0)
                reach = attrs.get('reach', 0)
                
                if shares > 1000 or reach > 10000:
                    viral_content.append({
                        'content_id': node,
                        'shares': shares,
                        'reach': reach,
                        'viral_score': min((shares + reach) / 1000, 1.0),
                        'risk_level': 'high' if shares > 5000 else 'medium'
                    })
        
        return sorted(viral_content, key=lambda x: x['viral_score'], reverse=True)
    
    def _analyze_amplification_networks(self, graph: nx.DiGraph, node_attributes: Dict) -> List[Dict]:
        """Analyze amplification networks"""
        amp_networks = []
        
        # Find nodes that share the same content
        content_sharers = defaultdict(list)
        for node, attrs in node_attributes.items():
            if 'shared_content' in attrs:
                content_id = attrs['shared_content']
                content_sharers[content_id].append(node)
        
        # Analyze each amplification network
        for content_id, sharers in content_sharers.items():
            if len(sharers) > 2:
                network_analysis = self._analyze_network_structure(graph, sharers)
                amp_networks.append({
                    'content_id': content_id,
                    'sharers': sharers,
                    'size': len(sharers),
                    'network_density': network_analysis['density'],
                    'risk_level': network_analysis['risk_level']
                })
        
        return amp_networks
    
    def _analyze_network_structure(self, graph: nx.DiGraph, nodes: List[str]) -> Dict:
        """Analyze structure of amplification network"""
        subgraph = graph.subgraph(nodes)
        
        density = nx.density(subgraph)
        
        risk_level = 'low'
        if density > 0.5:
            risk_level = 'high'
        elif density > 0.2:
            risk_level = 'medium'
        
        return {
            'density': density,
            'risk_level': risk_level
        }
    
    def _calculate_amplification_velocity(self, graph: nx.DiGraph, node_attributes: Dict) -> Dict:
        """Calculate amplification velocity"""
        velocity_data = {}
        
        for node, attrs in node_attributes.items():
            if attrs.get('type') == 'content':
                shares = attrs.get('shares', 0)
                time_posted = attrs.get('posting_time', '')
                
                if time_posted and shares > 0:
                    # Calculate shares per hour (simplified)
                    velocity = shares / 24  # Assuming 24 hours
                    velocity_data[node] = {
                        'velocity': velocity,
                        'shares': shares,
                        'risk_level': 'high' if velocity > 100 else 'medium' if velocity > 50 else 'low'
                    }
        
        return velocity_data

# Example usage
if __name__ == "__main__":
    # Create threat intelligence system
    threat_intel = GraphThreatIntelligence()
    
    # Add sample nodes
    threat_intel.add_content_node("content_1", {
        'type': 'content',
        'ai_score': 0.8,
        'shares': 5000,
        'reach': 50000,
        'posting_time': '2024-01-15T10:00:00Z'
    })
    
    threat_intel.add_user_node("user_1", {
        'type': 'user',
        'bot_score': 0.9,
        'account_age_days': 5,
        'posts_per_day': 100,
        'engagement_ratio': 0.05
    })
    
    threat_intel.add_user_node("user_2", {
        'type': 'user',
        'bot_score': 0.7,
        'account_age_days': 10,
        'posts_per_day': 80,
        'engagement_ratio': 0.08
    })
    
    # Add interactions
    threat_intel.add_interaction_edge("user_1", "content_1", {
        'interaction_type': 'share',
        'timestamp': '2024-01-15T10:05:00Z'
    })
    
    threat_intel.add_interaction_edge("user_2", "content_1", {
        'interaction_type': 'share',
        'timestamp': '2024-01-15T10:10:00Z'
    })
    
    # Analyze threat network
    analysis = threat_intel.analyze_threat_network()
    
    print("Threat Network Analysis:")
    print(f"Total Nodes: {analysis['network_statistics']['total_nodes']}")
    print(f"Total Edges: {analysis['network_statistics']['total_edges']}")
    print(f"Threat Clusters: {len(analysis['threat_clusters'])}")
    print(f"Bot Networks: {len(analysis['bot_networks'])}")
    print(f"Top Influencers: {len(analysis['influence_analysis']['top_influencers'])}")
    print(f"Overall Risk: {analysis['risk_assessment']['overall_risk']}")
    print(f"Risk Factors: {analysis['risk_assessment']['risk_factors']}")
    print(f"Recommendations: {analysis['risk_assessment']['recommendations']}")

