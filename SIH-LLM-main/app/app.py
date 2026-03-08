from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import os
from datetime import datetime
import pandas as pd
import networkx as nx

# Import our custom modules
from models.ai_detector import AIContentDetector
from models.stylometric_analyzer import StylometricAnalyzer
from models.threat_intelligence import ThreatIntelligenceGraph
from data_processor import DataProcessor

# Import all 7 modules of the National Cyber Defense Shield
from modules.module1_realtime_detection import RealTimeAIDetector
from modules.module2_attribution_forensics import AttributionForensics
from modules.module3_graph_intelligence import GraphThreatIntelligence
from modules.modules_4_7_complete import (
    CrossBorderIntelligence, AutomatedRiskAssessment, 
    VendorCollaboration, PrivacyCompliance
)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Initialize models
detector = AIContentDetector()
detector.use_simple_classifier()  # Initialize with fallback classifier
detector.initialize_transformer_models()  # Initialize advanced transformer models
stylometric_analyzer = StylometricAnalyzer()
threat_graph = ThreatIntelligenceGraph()
data_processor = DataProcessor()

# Initialize all 7 modules of the National Cyber Defense Shield
realtime_detector = RealTimeAIDetector()
realtime_detector.initialize_models()

attribution_forensics = AttributionForensics()
graph_threat_intel = GraphThreatIntelligence()
cross_border_intel = CrossBorderIntelligence()
risk_assessment = AutomatedRiskAssessment()
vendor_collaboration = VendorCollaboration()
privacy_compliance = PrivacyCompliance()

# Global variables to store analysis results
analysis_results = []
network_data = {}

@app.route('/')
def index():
    """Main dashboard"""
    return render_template('dashboard.html')

@app.route('/api/detect', methods=['POST'])
def detect_ai_content():
    """API endpoint for AI content detection"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        print(f"Analyzing text: {text[:100]}...")  # Debug log
        
        # Perform AI detection
        detection_result = detector.predict(text)
        print(f"Detection result: {detection_result}")  # Debug log
        
        # Perform stylometric analysis
        try:
            style_analysis = stylometric_analyzer.analyze_style(text)
        except Exception as style_error:
            print(f"Stylometric analysis failed: {style_error}")
            style_analysis = {"error": str(style_error)}
        
        # Store result
        result = {
            'id': len(analysis_results) + 1,
            'timestamp': datetime.now().isoformat(),
            'text': text[:200] + '...' if len(text) > 200 else text,
            'detection': detection_result,
            'stylometric': style_analysis
        }
        
        analysis_results.append(result)
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Detection failed with error: {e}")  # Debug log
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze-batch', methods=['POST'])
def analyze_batch():
    """Analyze multiple texts at once"""
    try:
        data = request.get_json()
        texts = data.get('texts', [])
        
        if not texts:
            return jsonify({'error': 'No texts provided'}), 400
        
        batch_results = []
        for i, text in enumerate(texts):
            detection_result = detector.predict(text)
            style_analysis = stylometric_analyzer.analyze_style(text)
            
            result = {
                'id': i + 1,
                'text': text[:100] + '...' if len(text) > 100 else text,
                'detection': detection_result,
                'stylometric': style_analysis
            }
            batch_results.append(result)
        
        return jsonify({'results': batch_results})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/network-analysis')
def network_analysis():
    """Generate network analysis"""
    try:
        # Create sample network
        graph = threat_graph.create_sample_network(50)
        
        # Detect communities
        communities = threat_graph.detect_communities()
        
        # Find influential nodes
        influential_nodes = threat_graph.find_influential_nodes(10)
        
        # Prepare network data for visualization
        nodes = []
        edges = []
        
        for node in graph.nodes(data=True):
            nodes.append({
                'id': node[0],
                'label': f'Node {node[0]}',
                'type': node[1].get('node_type', 'user'),
                'credibility': node[1].get('credibility_score', 0.5),
                'risk': threat_graph._assess_node_risk(node[0])
            })
        
        for edge in graph.edges():
            edges.append({
                'from': edge[0],
                'to': edge[1],
                'weight': 1
            })
        
        network_data = {
            'nodes': nodes,
            'edges': edges,
            'communities': communities,
            'influential_nodes': influential_nodes,
            'stats': {
                'total_nodes': len(nodes),
                'total_edges': len(edges),
                'avg_clustering': round(nx.average_clustering(graph), 3) if len(graph.nodes()) > 0 else 0
            }
        }
        
        return jsonify(network_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/threat-trace/<int:node_id>')
def trace_threat(node_id):
    """Trace threat propagation from a specific node"""
    try:
        if not hasattr(threat_graph, 'graph') or len(threat_graph.graph.nodes()) == 0:
            threat_graph.create_sample_network(50)
        
        flow_info = threat_graph.trace_information_flow(node_id)
        return jsonify(flow_info)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/statistics')
def get_statistics():
    """Get dashboard statistics"""
    try:
        # Calculate statistics from analysis results
        total_analyses = len(analysis_results)
        ai_generated_count = sum(1 for r in analysis_results 
                               if r['detection'].get('is_ai_generated', False))
        
        risk_levels = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0, 'MINIMAL': 0}
        for result in analysis_results:
            risk_level = result['detection'].get('risk_level', 'LOW')
            if risk_level in risk_levels:
                risk_levels[risk_level] += 1
        
        stats = {
            'total_analyses': total_analyses,
            'ai_generated_count': ai_generated_count,
            'human_generated_count': total_analyses - ai_generated_count,
            'risk_distribution': risk_levels,
            'detection_accuracy': 0.85,  # Placeholder
            'last_updated': datetime.now().isoformat()
        }
        
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/train-model', methods=['POST'])
def train_model():
    """Train the detection model"""
    try:
        # Create synthetic training data
        df = data_processor.create_synthetic_dataset(1000)
        texts, labels, features_df = data_processor.prepare_training_data(df)
        
        # Train the model
        detector.initialize_transformer_model()
        detector.train_simple_model(texts, labels, features_df)
        
        return jsonify({'message': 'Model trained successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== NATIONAL CYBER DEFENSE SHIELD - ALL 7 MODULES =====

@app.route('/api/module1/realtime-detection', methods=['POST'])
def module1_realtime_detection():
    """Module 1: Real-Time AI-Generated Content Detection"""
    try:
        data = request.get_json()
        content = {
            'text': data.get('text', ''),
            'metadata': data.get('metadata', {}),
            'spread_data': data.get('spread_data', {})
        }
        
        result = realtime_detector.detect_ai_content(content)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/module2/attribution-forensics', methods=['POST'])
def module2_attribution_forensics():
    """Module 2: Attribution and Forensics"""
    try:
        data = request.get_json()
        content = data.get('content', '')
        metadata = data.get('metadata', {})
        
        result = attribution_forensics.analyze_content(content, metadata)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/module3/graph-intelligence', methods=['POST'])
def module3_graph_intelligence():
    """Module 3: Graph-Based Threat Intelligence"""
    try:
        data = request.get_json()
        
        # Add nodes and edges to the graph
        for node_data in data.get('nodes', []):
            graph_threat_intel.add_content_node(node_data['id'], node_data)
        
        for edge_data in data.get('edges', []):
            graph_threat_intel.add_interaction_edge(
                edge_data['source'], edge_data['target'], edge_data
            )
        
        result = graph_threat_intel.analyze_threat_network()
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/module4/cross-border-sharing', methods=['POST'])
def module4_cross_border_sharing():
    """Module 4: Cross-Border Intelligence Sharing"""
    try:
        data = request.get_json()
        action = data.get('action', 'share_intelligence')
        
        if action == 'register_node':
            node_data = data.get('data', {})
            result = cross_border_intel.register_node(node_data)
            return jsonify(result)
            
        elif action == 'join_federation':
            node_id = data.get('node_id')
            token = data.get('token')
            result = cross_border_intel.join_federation(node_id, token)
            return jsonify(result)
            
        elif action == 'upload_alert':
            node_id = data.get('node_id')
            alert_data = data.get('alert_data', {})
            result = cross_border_intel.upload_alert(node_id, alert_data)
            return jsonify(result)
            
        elif action == 'get_ledger':
            requesting_node_id = data.get('requesting_node_id')
            result = cross_border_intel.get_ledger(requesting_node_id)
            return jsonify(result)
            
        else:
            # Default behavior - share intelligence
            threat_data = data.get('threat_data', {})
            target_countries = data.get('target_countries', [])
            result = cross_border_intel.share_threat_intelligence(threat_data, target_countries)
            return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/module5/risk-assessment', methods=['POST'])
def module5_risk_assessment():
    """Module 5: Automated Risk and Threat Assessment"""
    try:
        data = request.get_json()
        
        # Direct risk assessment (no action parameter needed)
        result = risk_assessment.assess_threat_risk(data)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/module6/vendor-collaboration', methods=['POST'])
def module6_vendor_collaboration():
    """Module 6: Vendor Collaboration and Red-Teaming"""
    try:
        data = request.get_json()
        action = data.get('action', 'collaborate')
        
        if action == 'register_vendor':
            vendor_data = data.get('data', {})
            result = vendor_collaboration.register_vendor(vendor_data)
            return jsonify(result)
            
        elif action == 'submit_sandbox_test':
            vendor_id = data.get('vendor_id')
            test_data = data.get('test_data', {})
            result = vendor_collaboration.submit_sandbox_test(vendor_id, test_data)
            return jsonify(result)
            
        else:
            # Default behavior - collaborate with vendors
            threat_data = data.get('threat_data', {})
            result = vendor_collaboration.collaborate_with_vendors(threat_data)
            return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/module7/privacy-compliance', methods=['POST'])
def module7_privacy_compliance():
    """Module 7: Privacy and Compliance Integration"""
    try:
        data = request.get_json()
        action = data.get('action', 'ensure_compliance')
        
        if action == 'apply_differential_privacy':
            privacy_data = data.get('data', [])
            epsilon = data.get('epsilon', 1.0)
            result = privacy_compliance.apply_differential_privacy(privacy_data, epsilon)
            return jsonify(result)
            
        elif action == 'run_federated_learning':
            result = privacy_compliance.run_federated_learning_simulation()
            return jsonify(result)
            
        elif action == 'explain_alert':
            alert_id = data.get('alert_id', 'test_alert_123')
            result = privacy_compliance.explain_alert(alert_id)
            return jsonify(result)
            
        elif action == 'manage_data_retention':
            result = privacy_compliance.manage_data_retention()
            return jsonify(result)
            
        elif action == 'log_consent':
            consent_data = data.get('consent_data', {})
            result = privacy_compliance.log_consent(consent_data)
            return jsonify(result)
            
        else:
            # Default behavior - ensure compliance
            threat_data = data.get('threat_data', {})
            result = privacy_compliance.ensure_compliance(threat_data)
            return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/complete-analysis', methods=['POST'])
def complete_analysis():
    """Complete analysis using all 7 modules"""
    try:
        data = request.get_json()
        content = data.get('content', '')
        metadata = data.get('metadata', {})
        spread_data = data.get('spread_data', {})
        
        # Module 1: Real-time detection
        module1_result = realtime_detector.detect_ai_content({
            'text': content,
            'metadata': metadata,
            'spread_data': spread_data
        })
        
        # Module 2: Attribution forensics
        module2_result = attribution_forensics.analyze_content(content, metadata)
        
        # Module 3: Graph intelligence (simplified)
        graph_threat_intel.add_content_node('content_1', {
            'type': 'content',
            'ai_score': module1_result.get('ai_confidence', 0.0),
            'content': content
        })
        module3_result = graph_threat_intel.analyze_threat_network()
        
        # Module 4: Cross-border sharing
        threat_data = {
            'content': content,
            'ai_score': module1_result.get('ai_confidence', 0.0),
            'attribution_confidence': module2_result.get('attribution_confidence', 0.0)
        }
        module4_result = cross_border_intel.share_threat_intelligence(threat_data, ['USA', 'EU'])
        
        # Module 5: Risk assessment
        module5_result = risk_assessment.assess_threat_risk(threat_data)
        
        # Module 6: Vendor collaboration
        module6_result = vendor_collaboration.collaborate_with_vendors(threat_data)
        
        # Module 7: Privacy compliance
        module7_result = privacy_compliance.ensure_compliance(threat_data)
        
        # Combine all results
        complete_result = {
            'module1_realtime_detection': module1_result,
            'module2_attribution_forensics': module2_result,
            'module3_graph_intelligence': module3_result,
            'module4_cross_border_sharing': module4_result,
            'module5_risk_assessment': module5_result,
            'module6_vendor_collaboration': module6_result,
            'module7_privacy_compliance': module7_result,
            'overall_assessment': {
                'is_ai_generated': module1_result.get('is_ai_generated', False),
                'ai_confidence': module1_result.get('ai_confidence', 0.0),
                'attribution_confidence': module2_result.get('attribution_confidence', 0.0),
                'overall_risk': module5_result.get('overall_risk_level', 'LOW'),
                'compliance_status': module7_result.get('compliance_status', 'unknown'),
                'timestamp': datetime.now().isoformat()
            }
        }
        
        return jsonify(complete_result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
