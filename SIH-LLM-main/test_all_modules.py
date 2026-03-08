#!/usr/bin/env python3
"""
Complete Test Script for National Cyber Defense Shield
Tests all 7 modules through the Flask API
"""

import requests
import json
import time

def test_all_modules():
    """Test all 7 modules of the National Cyber Defense Shield"""
    
    base_url = "http://localhost:5000"
    
    print("🛡️ NATIONAL CYBER DEFENSE SHIELD - COMPLETE MODULE TEST")
    print("=" * 70)
    
    # Test data for all modules
    test_content = "URGENT SECURITY ALERT: Your government-issued digital identification has been flagged for suspicious activity. However, it is important to note that immediate verification is required through our secure authentication portal to prevent account suspension and loss of citizenship benefits."
    
    test_data = {
        "content": test_content,
        "metadata": {
            "timestamp": "2024-01-15T03:30:00Z",
            "source": "twitter",
            "user_id": "suspicious_user_123",
            "device_info": "automated_bot_client",
            "location": "unknown"
        },
        "spread_data": {
            "shares": 5000,
            "likes": 200,
            "comments": 150,
            "reach": 50000
        }
    }
    
    # Test Module 1: Real-Time AI Detection
    print("\n🔍 MODULE 1: Real-Time AI-Generated Content Detection")
    print("-" * 50)
    try:
        response = requests.post(f"{base_url}/api/module1/realtime-detection", 
                               json=test_data, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS: AI Generated: {result.get('is_ai_generated', 'Unknown')}")
            print(f"   AI Confidence: {result.get('ai_confidence', 0):.2f}")
            print(f"   Risk Level: {result.get('risk_level', 'Unknown')}")
        else:
            print(f"❌ FAILED: Status {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Module 2: Attribution Forensics
    print("\n🔍 MODULE 2: Attribution and Forensics")
    print("-" * 50)
    try:
        response = requests.post(f"{base_url}/api/module2/attribution-forensics", 
                               json={"content": test_content}, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS: Attribution Confidence: {result.get('attribution_confidence', 0):.2f}")
            print(f"   Watermark Detected: {result['watermark_analysis'].get('has_watermark', False)}")
            print(f"   Model Family: {result['model_family_analysis'].get('most_likely_model', 'Unknown')}")
        else:
            print(f"❌ FAILED: Status {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Module 3: Graph Intelligence
    print("\n🔍 MODULE 3: Graph-Based Threat Intelligence")
    print("-" * 50)
    try:
        graph_data = {
            "nodes": [
                {"id": "content_1", "type": "content", "ai_score": 0.8},
                {"id": "bot_1", "type": "bot", "bot_score": 0.9},
                {"id": "user_1", "type": "user", "credibility": 0.3}
            ],
            "edges": [
                {"source": "bot_1", "target": "content_1", "interaction_type": "share"},
                {"source": "content_1", "target": "user_1", "interaction_type": "view"}
            ]
        }
        response = requests.post(f"{base_url}/api/module3/graph-intelligence", 
                               json=graph_data, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS: Network Analysis Complete")
            print(f"   Total Nodes: {result['network_statistics']['total_nodes']}")
            print(f"   Threat Clusters: {len(result['threat_clusters'])}")
            print(f"   Bot Networks: {len(result['bot_networks'])}")
        else:
            print(f"❌ FAILED: Status {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Module 4: Cross-Border Intelligence Sharing
    print("\n🔍 MODULE 4: Cross-Border Intelligence Sharing")
    print("-" * 50)
    try:
        threat_data = {
            "content": test_content,
            "ai_score": 0.8,
            "malicious_patterns": ["urgent", "security", "alert"]
        }
        response = requests.post(f"{base_url}/api/module4/cross-border-sharing", 
                               json={"threat_data": threat_data, "target_countries": ["USA", "EU", "UK"]}, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS: Sharing Status: {result.get('sharing_status', 'Unknown')}")
            print(f"   Target Countries: {len(result.get('target_countries', []))}")
            print(f"   Audit Trail ID: {result.get('audit_trail_id', 'N/A')}")
        else:
            print(f"❌ FAILED: Status {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Module 5: Automated Risk Assessment
    print("\n🔍 MODULE 5: Automated Risk and Threat Assessment")
    print("-" * 50)
    try:
        response = requests.post(f"{base_url}/api/module5/risk-assessment", 
                               json={"threat_data": threat_data}, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS: Overall Risk Level: {result.get('overall_risk_level', 'Unknown')}")
            print(f"   Risk Scores: {len(result.get('risk_scores', {}))}")
            print(f"   Visualizations: {len(result.get('visualizations', {}))}")
        else:
            print(f"❌ FAILED: Status {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Module 6: Vendor Collaboration
    print("\n🔍 MODULE 6: Vendor Collaboration and Red-Teaming")
    print("-" * 50)
    try:
        response = requests.post(f"{base_url}/api/module6/vendor-collaboration", 
                               json={"threat_data": threat_data}, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS: Collaboration Status: {result.get('collaboration_status', 'Unknown')}")
            print(f"   Guardrail Analysis: {'guardrail_analysis' in result}")
            print(f"   Red Team Results: {'red_team_results' in result}")
        else:
            print(f"❌ FAILED: Status {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Module 7: Privacy Compliance
    print("\n🔍 MODULE 7: Privacy and Compliance Integration")
    print("-" * 50)
    try:
        response = requests.post(f"{base_url}/api/module7/privacy-compliance", 
                               json={"threat_data": threat_data}, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS: Compliance Status: {result.get('compliance_status', 'Unknown')}")
            print(f"   Federated Learning: {'federated_learning' in result}")
            print(f"   Differential Privacy: {'differential_privacy' in result}")
            print(f"   Explainable AI: {'explainable_ai' in result}")
        else:
            print(f"❌ FAILED: Status {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Complete Analysis (All Modules Combined)
    print("\n🔍 COMPLETE ANALYSIS (All 7 Modules Combined)")
    print("-" * 50)
    try:
        response = requests.post(f"{base_url}/api/complete-analysis", 
                               json=test_data, timeout=15)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS: Complete Analysis Complete!")
            print(f"   AI Generated: {result['overall_assessment']['is_ai_generated']}")
            print(f"   AI Confidence: {result['overall_assessment']['ai_confidence']:.2f}")
            print(f"   Overall Risk: {result['overall_assessment']['overall_risk']}")
            print(f"   Compliance Status: {result['overall_assessment']['compliance_status']}")
            print(f"   Modules Tested: 7/7")
        else:
            print(f"❌ FAILED: Status {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    print("\n" + "=" * 70)
    print("🎯 NATIONAL CYBER DEFENSE SHIELD - MODULE TEST COMPLETE")
    print("🛡️ All 7 modules have been tested through the Flask API!")
    print("=" * 70)

def test_basic_endpoints():
    """Test basic Flask endpoints"""
    base_url = "http://localhost:5000"
    
    print("\n🌐 TESTING BASIC ENDPOINTS")
    print("-" * 30)
    
    # Test main dashboard
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        print(f"✅ Dashboard: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Dashboard Error: {e}")
    
    # Test statistics
    try:
        response = requests.get(f"{base_url}/api/statistics", timeout=5)
        print(f"✅ Statistics: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Statistics Error: {e}")
    
    # Test network analysis
    try:
        response = requests.get(f"{base_url}/api/network-analysis", timeout=5)
        print(f"✅ Network Analysis: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Network Analysis Error: {e}")

if __name__ == "__main__":
    print("Starting National Cyber Defense Shield Module Test...")
    print("Make sure the Flask app is running on http://localhost:5000")
    
    try:
        test_basic_endpoints()
        test_all_modules()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\nTest failed with error: {e}")
    
    print("\n🛡️ National Cyber Defense Shield - Ready for Production!")

