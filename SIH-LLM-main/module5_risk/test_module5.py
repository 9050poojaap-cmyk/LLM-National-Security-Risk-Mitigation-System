#!/usr/bin/env python3
"""
Module 5: Automated Risk & Threat Assessment - Unit Tests
"""

import pytest
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
import sys
import os

# Add the module path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from risk_assessment_service import (
    RiskAssessmentService,
    RiskCalculator,
    ThreatForecaster,
    RiskLevel,
    TriageStatus,
    RiskMetrics,
    MockDB,
    MockRedis
)

class TestRiskCalculator:
    """Test the risk calculation functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.calculator = RiskCalculator()
    
    def test_calculate_risk_score_minimal(self):
        """Test minimal risk score calculation"""
        metrics = RiskMetrics(
            detection_score=1.0,
            propagation_velocity=10.0,
            amplification_index=5.0,
            sensitivity_factor=1.0,
            recurrence_count=0,
            geographic_spread=1.0,
            temporal_intensity=2.0
        )
        
        risk_score, risk_level = self.calculator.calculate_risk_score(metrics)
        
        assert risk_score < 20
        assert risk_level == RiskLevel.MINIMAL
    
    def test_calculate_risk_score_critical(self):
        """Test critical risk score calculation"""
        metrics = RiskMetrics(
            detection_score=10.0,
            propagation_velocity=1000.0,
            amplification_index=100.0,
            sensitivity_factor=10.0,
            recurrence_count=10,
            geographic_spread=10.0,
            temporal_intensity=24.0
        )
        
        risk_score, risk_level = self.calculator.calculate_risk_score(metrics)
        
        assert risk_score >= 80
        assert risk_level == RiskLevel.CRITICAL
    
    def test_calculate_risk_score_high(self):
        """Test high risk score calculation"""
        metrics = RiskMetrics(
            detection_score=8.0,
            propagation_velocity=800.0,
            amplification_index=80.0,
            sensitivity_factor=8.0,
            recurrence_count=8,
            geographic_spread=8.0,
            temporal_intensity=20.0
        )
        
        risk_score, risk_level = self.calculator.calculate_risk_score(metrics)
        
        assert 60 <= risk_score < 80
        assert risk_level == RiskLevel.HIGH
    
    def test_risk_score_normalization(self):
        """Test that risk scores are properly normalized"""
        metrics = RiskMetrics(
            detection_score=5.0,
            propagation_velocity=500.0,
            amplification_index=50.0,
            sensitivity_factor=5.0,
            recurrence_count=5,
            geographic_spread=5.0,
            temporal_intensity=12.0
        )
        
        risk_score, risk_level = self.calculator.calculate_risk_score(metrics)
        
        assert 0 <= risk_score <= 100
        assert risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]

class TestThreatForecaster:
    """Test the threat forecasting functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.forecaster = ThreatForecaster()
    
    def test_forecast_propagation_insufficient_data(self):
        """Test forecasting with insufficient data"""
        historical_data = [
            {"timestamp": "2024-01-01T00:00:00", "propagation_velocity": 10},
            {"timestamp": "2024-01-01T01:00:00", "propagation_velocity": 15}
        ]
        
        forecast = self.forecaster.forecast_propagation("test_alert", historical_data)
        
        assert forecast["model_type"] == "default"
        assert len(forecast["next_24h_propagation"]) == 24
        assert forecast["peak_propagation"] == 0.0
    
    def test_forecast_propagation_sufficient_data(self):
        """Test forecasting with sufficient data"""
        # Generate 24 hours of historical data
        historical_data = []
        for i in range(24):
            timestamp = (datetime.now() - timedelta(hours=24-i)).isoformat()
            historical_data.append({
                "timestamp": timestamp,
                "propagation_velocity": 10 + i * 2,
                "amplification_index": 5 + i
            })
        
        forecast = self.forecaster.forecast_propagation("test_alert", historical_data)
        
        assert forecast["model_type"] == "ARIMA"
        assert len(forecast["next_24h_propagation"]) == 24
        assert "confidence_intervals" in forecast
        assert "forecast_accuracy" in forecast
    
    def test_generate_default_forecast(self):
        """Test default forecast generation"""
        forecast = self.forecaster._generate_default_forecast()
        
        assert forecast["model_type"] == "default"
        assert len(forecast["next_24h_propagation"]) == 24
        assert forecast["peak_propagation"] == 0.0
        assert forecast["forecast_accuracy"] == 0.0

class TestRiskAssessmentService:
    """Test the main risk assessment service"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.mock_redis = MockRedis()
        self.service = RiskAssessmentService(self.mock_db, self.mock_redis)
    
    def test_ingest_alert(self):
        """Test alert ingestion"""
        alert_data = {
            "detection_score": 8.5,
            "propagation_metrics": {
                "velocity": 500,
                "amplification": 75
            },
            "sensitivity_factor": 7.0,
            "recurrence_count": 3,
            "geographic_spread": 8.0,
            "temporal_intensity": 12.0,
            "threat_type": "ai_generated_disinformation"
        }
        
        result = self.service.ingest_alert(alert_data)
        
        assert "alert_id" in result
        assert "risk_score" in result
        assert "risk_level" in result
        assert "triage_status" in result
        assert "forecast" in result
        assert result["status"] == "assessed"
        
        # Verify risk score is within expected range
        assert 0 <= result["risk_score"] <= 100
        
        # Verify risk level is valid
        assert result["risk_level"] in [level.value for level in RiskLevel]
    
    def test_get_alert_forecast(self):
        """Test getting alert forecast"""
        # First ingest an alert
        alert_data = {
            "detection_score": 6.0,
            "propagation_metrics": {"velocity": 300, "amplification": 50},
            "sensitivity_factor": 5.0,
            "recurrence_count": 2,
            "geographic_spread": 6.0,
            "temporal_intensity": 8.0,
            "threat_type": "test_threat"
        }
        
        ingest_result = self.service.ingest_alert(alert_data)
        alert_id = ingest_result["alert_id"]
        
        # Get forecast
        forecast_result = self.service.get_alert_forecast(alert_id)
        
        assert "alert_id" in forecast_result
        assert "forecast" in forecast_result
        assert "last_updated" in forecast_result
    
    def test_update_triage_status(self):
        """Test updating triage status"""
        # First ingest an alert
        alert_data = {
            "detection_score": 5.0,
            "propagation_metrics": {"velocity": 200, "amplification": 30},
            "sensitivity_factor": 4.0,
            "recurrence_count": 1,
            "geographic_spread": 4.0,
            "temporal_intensity": 6.0,
            "threat_type": "test_threat"
        }
        
        ingest_result = self.service.ingest_alert(alert_data)
        alert_id = ingest_result["alert_id"]
        
        # Update triage status
        update_result = self.service.update_triage_status(alert_id, TriageStatus.MITIGATED)
        
        assert "alert_id" in update_result
        assert "triage_status" in update_result
        assert "updated_at" in update_result
        assert update_result["triage_status"] == TriageStatus.MITIGATED.value
    
    def test_get_risk_dashboard_data(self):
        """Test getting dashboard data"""
        dashboard_data = self.service.get_risk_dashboard_data()
        
        assert "total_alerts" in dashboard_data
        assert "risk_distribution" in dashboard_data
        assert "top_campaigns" in dashboard_data
        assert "risk_timeline" in dashboard_data
        assert "geographic_heatmap" in dashboard_data
        assert "propagation_graphs" in dashboard_data
        
        # Verify data types
        assert isinstance(dashboard_data["total_alerts"], int)
        assert isinstance(dashboard_data["risk_distribution"], dict)
        assert isinstance(dashboard_data["top_campaigns"], list)
        assert isinstance(dashboard_data["risk_timeline"], list)
        assert isinstance(dashboard_data["geographic_heatmap"], list)
        assert isinstance(dashboard_data["propagation_graphs"], list)
    
    def test_determine_triage_status(self):
        """Test triage status determination"""
        # Test critical risk
        triage_status = self.service._determine_triage_status(RiskLevel.CRITICAL)
        assert triage_status == TriageStatus.INVESTIGATING
        
        # Test high risk
        triage_status = self.service._determine_triage_status(RiskLevel.HIGH)
        assert triage_status == TriageStatus.INVESTIGATING
        
        # Test medium risk
        triage_status = self.service._determine_triage_status(RiskLevel.MEDIUM)
        assert triage_status == TriageStatus.NEW
        
        # Test low risk
        triage_status = self.service._determine_triage_status(RiskLevel.LOW)
        assert triage_status == TriageStatus.NEW
        
        # Test minimal risk
        triage_status = self.service._determine_triage_status(RiskLevel.MINIMAL)
        assert triage_status == TriageStatus.NEW

class TestIntegration:
    """Integration tests for complete workflows"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.mock_redis = MockRedis()
        self.service = RiskAssessmentService(self.mock_db, self.mock_redis)
    
    def test_complete_risk_assessment_workflow(self):
        """Test complete risk assessment workflow"""
        # 1. Ingest multiple alerts
        alerts = [
            {
                "detection_score": 9.0,
                "propagation_metrics": {"velocity": 900, "amplification": 90},
                "sensitivity_factor": 9.0,
                "recurrence_count": 5,
                "geographic_spread": 9.0,
                "temporal_intensity": 20.0,
                "threat_type": "ai_generated_disinformation"
            },
            {
                "detection_score": 7.0,
                "propagation_metrics": {"velocity": 700, "amplification": 70},
                "sensitivity_factor": 7.0,
                "recurrence_count": 3,
                "geographic_spread": 7.0,
                "temporal_intensity": 15.0,
                "threat_type": "coordinated_phishing"
            },
            {
                "detection_score": 5.0,
                "propagation_metrics": {"velocity": 500, "amplification": 50},
                "sensitivity_factor": 5.0,
                "recurrence_count": 2,
                "geographic_spread": 5.0,
                "temporal_intensity": 10.0,
                "threat_type": "bot_network"
            }
        ]
        
        ingested_alerts = []
        for alert_data in alerts:
            result = self.service.ingest_alert(alert_data)
            ingested_alerts.append(result)
        
        # 2. Verify all alerts were ingested
        assert len(ingested_alerts) == 3
        for result in ingested_alerts:
            assert result["status"] == "assessed"
            assert "alert_id" in result
        
        # 3. Update triage status for high-risk alerts
        for result in ingested_alerts:
            if result["risk_level"] in ["CRITICAL", "HIGH"]:
                update_result = self.service.update_triage_status(
                    result["alert_id"], 
                    TriageStatus.INVESTIGATING
                )
                assert update_result["triage_status"] == TriageStatus.INVESTIGATING.value
        
        # 4. Get forecasts for all alerts
        for result in ingested_alerts:
            forecast_result = self.service.get_alert_forecast(result["alert_id"])
            assert "forecast" in forecast_result
        
        # 5. Get dashboard data
        dashboard_data = self.service.get_risk_dashboard_data()
        assert dashboard_data["total_alerts"] >= 3
        
        # 6. Verify risk distribution
        risk_distribution = dashboard_data["risk_distribution"]
        assert sum(risk_distribution.values()) >= 3
        
        # 7. Verify top campaigns
        top_campaigns = dashboard_data["top_campaigns"]
        assert len(top_campaigns) >= 1
        
        # 8. Verify geographic heatmap
        geographic_heatmap = dashboard_data["geographic_heatmap"]
        assert len(geographic_heatmap) >= 1
    
    def test_risk_score_reproducibility(self):
        """Test that risk scores are reproducible"""
        alert_data = {
            "detection_score": 6.5,
            "propagation_metrics": {"velocity": 650, "amplification": 65},
            "sensitivity_factor": 6.5,
            "recurrence_count": 3,
            "geographic_spread": 6.5,
            "temporal_intensity": 13.0,
            "threat_type": "test_reproducibility"
        }
        
        # Ingest the same alert multiple times
        results = []
        for _ in range(3):
            result = self.service.ingest_alert(alert_data)
            results.append(result)
        
        # Verify risk scores are consistent (within small tolerance)
        risk_scores = [result["risk_score"] for result in results]
        assert all(abs(score - risk_scores[0]) < 0.1 for score in risk_scores)
        
        # Verify risk levels are consistent
        risk_levels = [result["risk_level"] for result in results]
        assert all(level == risk_levels[0] for level in risk_levels)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
