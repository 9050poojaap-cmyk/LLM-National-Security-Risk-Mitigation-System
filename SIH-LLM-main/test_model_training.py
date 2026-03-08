#!/usr/bin/env python3
"""
Test Model Training Functionality
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def test_model_training():
    """Test the model training functionality"""
    print("🤖 Testing Model Training...")
    
    try:
        from models.ai_detector import AIContentDetector
        from data_processor import DataProcessor
        
        # Initialize components
        detector = AIContentDetector()
        data_processor = DataProcessor()
        
        print("✅ Components initialized successfully")
        
        # Create synthetic training data
        print("📊 Creating synthetic training data...")
        df = data_processor.create_synthetic_dataset(100)  # Smaller dataset for testing
        
        print(f"✅ Created dataset with {len(df)} samples")
        
        # Prepare training data
        texts, labels, features_df = data_processor.prepare_training_data(df)
        
        print(f"✅ Prepared training data: {len(texts)} texts, {len(features_df)} features")
        
        # Train the model
        print("🎯 Training model...")
        detector.train_simple_model(texts, labels, features_df)
        
        print("✅ Model training completed successfully!")
        print(f"   Model trained: {detector.is_trained}")
        
        # Test prediction
        print("🔍 Testing prediction...")
        test_text = "URGENT: Your account has been compromised. Click here immediately to secure it."
        result = detector.predict(test_text)
        
        print(f"✅ Prediction successful!")
        print(f"   AI Generated: {result.get('is_ai_generated', 'Unknown')}")
        print(f"   AI Score: {result.get('ai_score', 0):.2f}")
        print(f"   Risk Level: {result.get('risk_level', 'Unknown')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model training failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🛡️ NATIONAL CYBER DEFENSE SHIELD - MODEL TRAINING TEST")
    print("=" * 60)
    
    success = test_model_training()
    
    if success:
        print("\n🎉 MODEL TRAINING TEST PASSED!")
        print("✅ The model training functionality is working correctly!")
    else:
        print("\n❌ MODEL TRAINING TEST FAILED!")
        print("Please check the error messages above.")
    
    print("=" * 60)

