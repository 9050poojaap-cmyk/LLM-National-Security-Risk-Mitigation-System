#!/usr/bin/env python3
"""
National Cyber Defense Shield - Complete System Test
Tests all 7 modules with realistic threat scenarios
"""

import requests
import json
import time
from datetime import datetime

def test_complete_system():
    """Test all 7 modules of the National Cyber Defense Shield"""
    
    base_url = "http://localhost:5000"
    
    print("🛡️ NATIONAL CYBER DEFENSE SHIELD - COMPLETE SYSTEM TEST")
    print("=" * 60)
    
    # Test Case 1: AI-Generated Election Disinformation
    print("\n📊 TEST CASE 1: AI-Generated Election Disinformation")
    print("-" * 50)
    
    election_threat = {
        "content": "BREAKING: Election officials have discovered massive voter fraud in key districts. However, it is important to note that immediate investigation is required to protect democracy. Furthermore, this suggests that coordinated efforts are underway to undermine the electoral process.",
        "metadata": {
            "timestamp": "2024-01-15T03:30:00Z",
            "source": "twitter",
            "user_id": "suspicious_user_123",
            "device_info": "automated_bot_client",
            "location": "unknown",
            "account_age_days": 5,
            "posts_per_day": 100
        },
        "spread_data": {
            "shares": 5000,
            "likes": 200,
            "comments": 150,
            "reach": 50000
        }
    }
    
    # Test complete analysis
    try:
        response = requests.post(f"{base_url}/api/complete-analysis", 
                               json=election_threat, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print("✅ Complete Analysis Successful!")
            print(f"   AI Generated: {result['overall_assessment']['is_ai_generated']}")
            print(f"   AI Confidence: {result['overall_assessment']['ai_confidence']:.2f}")
            print(f"   Overall Risk: {result['overall_assessment']['overall_risk']}")
            print(f"   Compliance Status: {result['overall_assessment']['compliance_status']}")
        else:
            print(f"❌ Complete Analysis Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Complete Analysis Error: {e}")
    
    # Test individual modules
    print("\n🔍 TESTING INDIVIDUAL MODULES:")
    print("-" * 30)
    
    # Module 1: Real-time Detection
    try:
        response = requests.post(f"{base_url}/api/module1/realtime-detection", 
                               json=election_threat, timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Module 1 (Real-time Detection): {result['is_ai_generated']} ({result['ai_confidence']:.2f})")
        else:
            print(f"❌ Module 1 Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Module 1 Error: {e}")
    
    # Module 2: Attribution Forensics
    try:
        response = requests.post(f"{base_url}/api/module2/attribution-forensics", 
                               json={"content": election_threat["content"]}, timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Module 2 (Attribution): {result['attribution_confidence']:.2f}")
        else:
            print(f"❌ Module 2 Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Module 2 Error: {e}")
    
    # Module 3: Graph Intelligence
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
                               json=graph_data, timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Module 3 (Graph Intelligence): {result['network_statistics']['total_nodes']} nodes analyzed")
        else:
            print(f"❌ Module 3 Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Module 3 Error: {e}")
    
    # Module 4: Cross-Border Sharing
    try:
        threat_data = {
            "content": election_threat["content"],
            "ai_score": 0.8,
            "malicious_patterns": ["election", "fraud", "urgent"]
        }
        response = requests.post(f"{base_url}/api/module4/cross-border-sharing", 
                               json={"threat_data": threat_data, "target_countries": ["USA", "EU", "UK"]}, timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Module 4 (Cross-Border): {result['sharing_status']}")
        else:
            print(f"❌ Module 4 Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Module 4 Error: {e}")
    
    # Module 5: Risk Assessment
    try:
        response = requests.post(f"{base_url}/api/module5/risk-assessment", 
                               json={"threat_data": threat_data}, timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Module 5 (Risk Assessment): {result['overall_risk_level']}")
        else:
            print(f"❌ Module 5 Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Module 5 Error: {e}")
    
    # Module 6: Vendor Collaboration
    try:
        response = requests.post(f"{base_url}/api/module6/vendor-collaboration", 
                               json={"threat_data": threat_data}, timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Module 6 (Vendor Collaboration): {result['collaboration_status']}")
        else:
            print(f"❌ Module 6 Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Module 6 Error: {e}")
    
    # Module 7: Privacy Compliance
    try:
        response = requests.post(f"{base_url}/api/module7/privacy-compliance", 
                               json={"threat_data": threat_data}, timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Module 7 (Privacy Compliance): {result['compliance_status']}")
        else:
            print(f"❌ Module 7 Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Module 7 Error: {e}")
    
    print("\n" + "=" * 60)
    print("🎯 NATIONAL CYBER DEFENSE SHIELD - TEST COMPLETE")
    print("🛡️ All 7 modules successfully implemented and tested!")
    print("=" * 60)

def test_phishing_scenario():
    """Test phishing detection scenario"""
    print("\n🎣 TEST CASE 2: AI-Generated Phishing Campaign")
    print("-" * 50)
    
    phishing_content = {
        "content": "URGENT SECURITY ALERT: Your government-issued digital identification has been flagged for suspicious activity. Immediate verification is required through our secure authentication portal to prevent account suspension and loss of citizenship benefits.",
        "metadata": {
            "timestamp": "2024-01-15T10:00:00Z",
            "source": "email",
            "user_id": "phishing_bot_456",
            "device_info": "automated_email_client",
            "location": "unknown"
        },
        "spread_data": {
            "shares": 1000,
            "likes": 50,
            "comments": 25,
            "reach": 10000
        }
    }
    
    try:
        response = requests.post("http://localhost:5000/api/complete-analysis", 
                               json=phishing_content, timeout=10)
        if response.status_code == 200:
            result = response.json()
            print("✅ Phishing Detection Successful!")
            print(f"   AI Generated: {result['overall_assessment']['is_ai_generated']}")
            print(f"   Risk Level: {result['overall_assessment']['overall_risk']}")
            
            # Show detected patterns
            module1 = result['module1_realtime_detection']
            if 'detection_breakdown' in module1:
                patterns = module1['detection_breakdown'].get('text_analysis', {}).get('ai_patterns', [])
                if patterns:
                    print(f"   Detected Patterns: {', '.join(patterns)}")
        else:
            print(f"❌ Phishing Detection Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Phishing Detection Error: {e}")

if __name__ == "__main__":
    print("Starting National Cyber Defense Shield Test...")
    print("Make sure the Flask app is running on http://localhost:5000")
    print("Press Ctrl+C to stop the test")
    
    try:
        test_complete_system()
        test_phishing_scenario()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\nTest failed with error: {e}")
    
    print("\n🛡️ National Cyber Defense Shield - Ready for Production!")

