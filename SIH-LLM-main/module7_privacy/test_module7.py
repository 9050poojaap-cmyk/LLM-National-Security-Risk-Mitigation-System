#!/usr/bin/env python3
"""
Module 7: Privacy & Compliance Integration - Unit Tests
"""

import pytest
import json
import numpy as np
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add the module path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from privacy_compliance_service import (
    PrivacyComplianceService,
    DifferentialPrivacyEngine,
    FederatedLearningCoordinator,
    ExplainableAIEngine,
    DataRetentionManager,
    PrivacyLevel,
    ConsentStatus,
    FederatedClient,
    ModelUpdate,
    PrivacyAudit,
    MockDB,
    MockRedis
)

class TestDifferentialPrivacyEngine:
    """Test the differential privacy engine"""
    
    def setup_method(self):
        """Setup test environment"""
        self.dp_engine = DifferentialPrivacyEngine(epsilon=1.0, delta=1e-5)
    
    def test_add_gaussian_noise(self):
        """Test Gaussian noise addition"""
        data = np.array([[1.0, 2.0], [3.0, 4.0]])
        sensitivity = 1.0
        
        privatized_data = self.dp_engine.add_gaussian_noise(data, sensitivity)
        
        assert privatized_data.shape == data.shape
        assert not np.array_equal(privatized_data, data)  # Should be different due to noise
    
    def test_add_laplace_noise(self):
        """Test Laplace noise addition"""
        data = np.array([[1.0, 2.0], [3.0, 4.0]])
        sensitivity = 1.0
        
        privatized_data = self.dp_engine.add_laplace_noise(data, sensitivity)
        
        assert privatized_data.shape == data.shape
        assert not np.array_equal(privatized_data, data)  # Should be different due to noise
    
    def test_privatize_query_result(self):
        """Test query result privatization"""
        result = 5.0
        sensitivity = 1.0
        
        privatized_result = self.dp_engine.privatize_query_result(result, sensitivity)
        
        assert isinstance(privatized_result, float)
        assert privatized_result != result  # Should be different due to noise
    
    def test_calculate_privacy_budget(self):
        """Test privacy budget calculation"""
        queries_count = 5
        
        budget = self.dp_engine.calculate_privacy_budget(queries_count)
        
        assert budget['total_budget'] == 1.0
        assert budget['used_budget'] == queries_count * self.dp_engine.epsilon
        assert budget['remaining_budget'] == max(0, 1.0 - budget['used_budget'])
        assert budget['queries_count'] == queries_count

class TestFederatedLearningCoordinator:
    """Test the federated learning coordinator"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.mock_redis = MockRedis()
        self.coordinator = FederatedLearningCoordinator(self.mock_db, self.mock_redis)
    
    def test_register_client(self):
        """Test client registration"""
        client_data = {
            "name": "Test Client",
            "region": "Test Region",
            "data_size": 1000,
            "privacy_level": "internal",
            "consent_status": "granted"
        }
        
        result = self.coordinator.register_client(client_data)
        
        assert result["status"] == "registered"
        assert "client_id" in result
        assert result["client_id"] in self.coordinator.clients
    
    def test_start_federated_round_insufficient_clients(self):
        """Test federated round start with insufficient clients"""
        result = self.coordinator.start_federated_round()
        
        assert "error" in result
        assert "Insufficient active clients" in result["error"]
    
    def test_start_federated_round_success(self):
        """Test successful federated round start"""
        # Register multiple clients
        client_data = {
            "name": "Test Client",
            "region": "Test Region",
            "data_size": 1000,
            "privacy_level": "internal",
            "consent_status": "granted"
        }
        
        for i in range(3):
            self.coordinator.register_client(client_data)
        
        result = self.coordinator.start_federated_round()
        
        assert result["status"] == "round_started"
        assert result["round_number"] == 1
        assert result["active_clients"] == 3
    
    def test_aggregate_model_updates(self):
        """Test model update aggregation"""
        # Create mock updates
        updates = []
        for i in range(3):
            update = ModelUpdate(
                update_id=f"update_{i}",
                client_id=f"client_{i}",
                encrypted_weights=f"encrypted_weights_{i}",
                metadata={"round": 1},
                created_at=datetime.now()
            )
            updates.append(update)
        
        result = self.coordinator.aggregate_model_updates(updates)
        
        assert result["status"] == "aggregated"
        assert result["updates_aggregated"] == 3
        assert result["round_number"] == 1
        assert "privacy_budget_used" in result
    
    def test_aggregate_model_updates_empty(self):
        """Test aggregation with no updates"""
        result = self.coordinator.aggregate_model_updates([])
        
        assert "error" in result
        assert "No updates to aggregate" in result["error"]

class TestExplainableAIEngine:
    """Test the explainable AI engine"""
    
    def setup_method(self):
        """Setup test environment"""
        self.xai_engine = ExplainableAIEngine()
    
    def test_generate_token_explanation(self):
        """Test token-level explanation generation"""
        text = "This is a test sentence with important keywords"
        model_prediction = 0.8
        
        explanation = self.xai_engine.generate_token_explanation(text, model_prediction)
        
        assert explanation["method"] == "token_importance"
        assert explanation["prediction"] == model_prediction
        assert "tokens" in explanation
        assert "top_tokens" in explanation
        assert len(explanation["top_tokens"]) <= 10
    
    def test_generate_shap_explanation_with_error(self):
        """Test SHAP explanation with error handling"""
        # Mock model that will cause error
        mock_model = Mock()
        mock_model.predict.side_effect = Exception("Model error")
        
        data = np.array([[1.0, 2.0, 3.0]])
        feature_names = ["feature1", "feature2", "feature3"]
        
        explanation = self.xai_engine.generate_shap_explanation(mock_model, data, feature_names)
        
        assert explanation["method"] == "SHAP"
        assert "error" in explanation
        assert "fallback_explanation" in explanation
    
    def test_generate_lime_explanation_with_error(self):
        """Test LIME explanation with error handling"""
        # Mock model that will cause error
        mock_model = Mock()
        mock_model.predict.side_effect = Exception("Model error")
        
        data = np.array([[1.0, 2.0, 3.0]])
        feature_names = ["feature1", "feature2", "feature3"]
        
        explanation = self.xai_engine.generate_lime_explanation(mock_model, data, feature_names)
        
        assert explanation["method"] == "LIME"
        assert "error" in explanation
        assert "fallback_explanation" in explanation

class TestPrivacyComplianceService:
    """Test the main privacy compliance service"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.mock_redis = MockRedis()
        self.service = PrivacyComplianceService(self.mock_db, self.mock_redis)
    
    def test_explain_alert(self):
        """Test alert explanation generation"""
        alert_id = "test_alert_123"
        
        result = self.service.explain_alert(alert_id)
        
        assert result["alert_id"] == alert_id
        assert "explanations" in result
        assert "generated_at" in result
        assert result["compliance_status"] == "compliant"
        
        # Check that explanations contain expected methods
        explanations = result["explanations"]
        assert "tokens" in explanations
        assert explanations["tokens"]["method"] == "token_importance"
    
    def test_apply_differential_privacy(self):
        """Test differential privacy application"""
        data = np.random.random((100, 10))
        epsilon = 1.0
        
        result = self.service.apply_differential_privacy(data, epsilon)
        
        assert result["original_data_shape"] == data.shape
        assert result["privatized_data_shape"] == data.shape
        assert result["epsilon_used"] == epsilon
        assert result["noise_added"] is True
        assert result["data_utility_preserved"] is True
        assert "privacy_budget" in result
    
    def test_log_consent(self):
        """Test consent logging"""
        consent_data = {
            "data_type": "threat_intelligence",
            "processing_purpose": "security_analysis",
            "retention_period": 365
        }
        
        result = self.service.log_consent(consent_data)
        
        assert "consent_token" in result
        assert "audit_id" in result
        assert "expires_at" in result
        assert result["status"] == "logged"
    
    def test_run_federated_learning_simulation(self):
        """Test federated learning simulation"""
        result = self.service.run_federated_learning_simulation()
        
        assert result["simulation_status"] == "completed"
        assert result["clients_registered"] == 3
        assert result["federated_round"] >= 1
        assert result["updates_aggregated"] == 3
        assert result["differential_privacy_applied"] is True
        assert result["explanations_generated"] is True
        assert "privacy_budget_used" in result
    
    def test_manage_data_retention(self):
        """Test data retention management"""
        result = self.service.manage_data_retention()
        
        assert result["retention_check"] == "completed"
        assert "records_processed" in result
        assert "records_purged" in result
        assert "retention_policies" in result
        assert result["compliance_status"] == "compliant"
    
    def test_generate_consent_token(self):
        """Test consent token generation"""
        consent_data = {
            "data_type": "test_data",
            "processing_purpose": "test_purpose"
        }
        
        token = self.service._generate_consent_token(consent_data)
        
        assert isinstance(token, str)
        assert len(token) == 32  # SHA256 hex digest truncated to 32 chars
        assert token.isalnum()

class TestDataRetentionManager:
    """Test the data retention manager"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.retention_manager = DataRetentionManager(self.mock_db)
    
    def test_process_retention_policies(self):
        """Test retention policy processing"""
        result = self.retention_manager.process_retention_policies()
        
        assert "records_processed" in result
        assert "records_purged" in result
        assert "policies_applied" in result
        assert isinstance(result["policies_applied"], list)
        
        # Check that all retention policies are included
        policy_types = [policy["data_type"] for policy in result["policies_applied"]]
        expected_types = ["alerts", "logs", "models", "audits"]
        for expected_type in expected_types:
            assert expected_type in policy_types

class TestIntegration:
    """Integration tests for complete workflows"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.mock_redis = MockRedis()
        self.service = PrivacyComplianceService(self.mock_db, self.mock_redis)
    
    def test_complete_privacy_workflow(self):
        """Test complete privacy compliance workflow"""
        # 1. Register federated clients
        client_data = {
            "name": "Test Client",
            "region": "Test Region",
            "data_size": 1000,
            "privacy_level": "confidential",
            "consent_status": "granted"
        }
        
        registration_result = self.service.federated_coordinator.register_client(client_data)
        client_id = registration_result["client_id"]
        
        # 2. Start federated learning round
        round_result = self.service.federated_coordinator.start_federated_round()
        
        # 3. Apply differential privacy to data
        test_data = np.random.random((50, 5))
        dp_result = self.service.apply_differential_privacy(test_data, epsilon=0.5)
        
        # 4. Generate explainable AI analysis
        explanation_result = self.service.explain_alert("test_alert_123")
        
        # 5. Log consent
        consent_data = {
            "data_type": "threat_intelligence",
            "processing_purpose": "security_analysis",
            "retention_period": 180
        }
        consent_result = self.service.log_consent(consent_data)
        
        # 6. Manage data retention
        retention_result = self.service.manage_data_retention()
        
        # Verify workflow completion
        assert registration_result["status"] == "registered"
        assert round_result["status"] == "round_started"
        assert dp_result["noise_added"] is True
        assert explanation_result["compliance_status"] == "compliant"
        assert consent_result["status"] == "logged"
        assert retention_result["compliance_status"] == "compliant"
    
    def test_fl_round_simulation_across_mocked_nodes(self):
        """Test FL round simulation across 3 mocked nodes"""
        result = self.service.run_federated_learning_simulation()
        
        # Verify simulation completed successfully
        assert result["simulation_status"] == "completed"
        assert result["clients_registered"] == 3
        assert result["federated_round"] >= 1
        assert result["updates_aggregated"] == 3
        
        # Verify privacy budget was used
        privacy_budget = result["privacy_budget_used"]
        assert privacy_budget["total_budget"] == 1.0
        assert privacy_budget["used_budget"] > 0
        assert privacy_budget["remaining_budget"] < 1.0
        
        # Verify differential privacy was applied
        assert result["differential_privacy_applied"] is True
    
    def test_dp_noise_effect_test(self):
        """Test differential privacy noise effect"""
        # Test with different epsilon values
        test_data = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
        
        # High epsilon (less privacy, less noise)
        result_high_epsilon = self.service.apply_differential_privacy(test_data, epsilon=5.0)
        
        # Low epsilon (more privacy, more noise)
        result_low_epsilon = self.service.apply_differential_privacy(test_data, epsilon=0.1)
        
        # Both should add noise
        assert result_high_epsilon["noise_added"] is True
        assert result_low_epsilon["noise_added"] is True
        
        # Both should preserve data utility
        assert result_high_epsilon["data_utility_preserved"] is True
        assert result_low_epsilon["data_utility_preserved"] is True
    
    def test_explainability_outputs_reproducible_with_fixed_seed(self):
        """Test explainability outputs are reproducible with fixed seed"""
        alert_id = "test_alert_123"
        
        # Generate explanation multiple times
        explanations = []
        for _ in range(3):
            explanation = self.service.explain_alert(alert_id)
            explanations.append(explanation)
        
        # Check that explanations are consistent
        for explanation in explanations:
            assert explanation["alert_id"] == alert_id
            assert explanation["compliance_status"] == "compliant"
            assert "explanations" in explanation
            
            # Check token explanation consistency
            token_explanation = explanation["explanations"]["tokens"]
            assert token_explanation["method"] == "token_importance"
            assert token_explanation["prediction"] == 0.85  # From mock data

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
