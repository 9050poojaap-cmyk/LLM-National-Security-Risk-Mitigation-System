#!/usr/bin/env python3
"""
Simple test script to verify the National Cyber Defense Shield is working
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def test_imports():
    """Test all module imports"""
    print("🛡️ Testing National Cyber Defense Shield Imports...")
    
    try:
        # Test Module 1
        from modules.module1_realtime_detection import RealTimeAIDetector
        print("✅ Module 1 (Real-Time Detection): Import successful")
        
        # Test Module 2
        from modules.module2_attribution_forensics import AttributionForensics
        print("✅ Module 2 (Attribution Forensics): Import successful")
        
        # Test Module 3
        from modules.module3_graph_intelligence import GraphThreatIntelligence
        print("✅ Module 3 (Graph Intelligence): Import successful")
        
        # Test Modules 4-7
        from modules.modules_4_7_complete import (
            CrossBorderIntelligence, AutomatedRiskAssessment, 
            VendorCollaboration, PrivacyCompliance
        )
        print("✅ Modules 4-7 (Complete System): Import successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality of each module"""
    print("\n🔍 Testing Basic Functionality...")
    
    try:
        # Test Module 1
        from modules.module1_realtime_detection import RealTimeAIDetector
        detector = RealTimeAIDetector()
        detector.initialize_models()
        print("✅ Module 1: Initialization successful")
        
        # Test Module 2
        from modules.module2_attribution_forensics import AttributionForensics
        forensics = AttributionForensics()
        print("✅ Module 2: Initialization successful")
        
        # Test Module 3
        from modules.module3_graph_intelligence import GraphThreatIntelligence
        graph_intel = GraphThreatIntelligence()
        print("✅ Module 3: Initialization successful")
        
        # Test Modules 4-7
        from modules.modules_4_7_complete import (
            CrossBorderIntelligence, AutomatedRiskAssessment, 
            VendorCollaboration, PrivacyCompliance
        )
        
        cross_border = CrossBorderIntelligence()
        risk_assessment = AutomatedRiskAssessment()
        vendor_collab = VendorCollaboration()
        privacy_compliance = PrivacyCompliance()
        
        print("✅ Modules 4-7: Initialization successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        return False

def test_detection():
    """Test AI detection functionality"""
    print("\n🤖 Testing AI Detection...")
    
    try:
        from modules.module1_realtime_detection import RealTimeAIDetector
        
        detector = RealTimeAIDetector()
        detector.initialize_models()
        
        # Test with AI-generated content
        test_content = {
            'text': 'URGENT SECURITY ALERT: Your government-issued digital identification has been flagged for suspicious activity. However, it is important to note that immediate verification is required.',
            'metadata': {
                'timestamp': '2024-01-15T03:30:00Z',
                'source': 'twitter',
                'user_id': 'test_user',
                'device_info': 'automated_bot_client'
            },
            'spread_data': {
                'shares': 1000,
                'likes': 50,
                'comments': 25,
                'reach': 10000
            }
        }
        
        result = detector.detect_ai_content(test_content)
        
        print(f"✅ Detection Result:")
        print(f"   AI Generated: {result.get('is_ai_generated', 'Unknown')}")
        print(f"   AI Confidence: {result.get('ai_confidence', 0):.2f}")
        print(f"   Risk Level: {result.get('risk_level', 'Unknown')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Detection test failed: {e}")
        return False

def test_attribution():
    """Test attribution forensics"""
    print("\n🔍 Testing Attribution Forensics...")
    
    try:
        from modules.module2_attribution_forensics import AttributionForensics
        
        forensics = AttributionForensics()
        
        test_content = "However, it is important to note that this suggests coordinated efforts are underway to undermine the electoral process."
        
        result = forensics.analyze_content(test_content)
        
        print(f"✅ Attribution Result:")
        print(f"   Attribution Confidence: {result.get('attribution_confidence', 0):.2f}")
        print(f"   Watermark Detected: {result['watermark_analysis'].get('has_watermark', False)}")
        print(f"   Model Family: {result['model_family_analysis'].get('most_likely_model', 'Unknown')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Attribution test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🛡️ NATIONAL CYBER DEFENSE SHIELD - SYSTEM TEST")
    print("=" * 60)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import tests failed. Please check dependencies.")
        return False
    
    # Test basic functionality
    if not test_basic_functionality():
        print("\n❌ Basic functionality tests failed.")
        return False
    
    # Test detection
    if not test_detection():
        print("\n❌ Detection tests failed.")
        return False
    
    # Test attribution
    if not test_attribution():
        print("\n❌ Attribution tests failed.")
        return False
    
    print("\n" + "=" * 60)
    print("🎉 ALL TESTS PASSED!")
    print("🛡️ National Cyber Defense Shield is ready for deployment!")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

