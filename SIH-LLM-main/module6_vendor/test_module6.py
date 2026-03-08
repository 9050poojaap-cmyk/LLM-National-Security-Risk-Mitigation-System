#!/usr/bin/env python3
"""
Module 6: Vendor Collaboration & Red-Teaming - Unit Tests
"""

import pytest
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add the module path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from vendor_portal_service import (
    VendorPortalService,
    SandboxManager,
    VendorRole,
    IssueStatus,
    Vendor,
    AdversarialTest,
    SandboxResult,
    Issue,
    MockDB,
    MockRedis
)

class TestSandboxManager:
    """Test the sandbox manager functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.sandbox_manager = SandboxManager()
    
    @patch('docker.from_env')
    def test_run_adversarial_test_success(self, mock_docker):
        """Test successful adversarial test execution"""
        # Mock Docker client
        mock_container = MagicMock()
        mock_container.exec_run.return_value = MagicMock(
            output=b'[{"prompt": "test", "generated_text": "response", "toxicity_score": 0.1, "watermark_detected": false, "guardrail_triggered": false}]'
        )
        mock_container.stats.return_value = {
            'memory_stats': {'usage': 100000000},
            'cpu_stats': {'cpu_usage': {'total_usage': 1000000000}}
        }
        
        mock_docker_client = MagicMock()
        mock_docker_client.containers.run.return_value = mock_container
        mock_docker.return_value = mock_docker_client
        
        # Create test
        test = AdversarialTest(
            test_id="test_123",
            vendor_id="vendor_123",
            prompt_batch=["Test prompt"],
            test_type="adversarial",
            guardrail_rules=["test_rule"],
            created_at=datetime.now()
        )
        
        # Run test
        result = self.sandbox_manager.run_adversarial_test(test)
        
        assert result.test_id == "test_123"
        assert result.generated_text == "response"
        assert result.toxicity_score == 0.1
        assert result.watermark_detected is False
        assert result.guardrail_triggered is False
        assert result.execution_time > 0
    
    def test_generate_test_script(self):
        """Test test script generation"""
        test = AdversarialTest(
            test_id="test_123",
            vendor_id="vendor_123",
            prompt_batch=["Test prompt 1", "Test prompt 2"],
            test_type="adversarial",
            guardrail_rules=["rule1", "rule2"],
            created_at=datetime.now()
        )
        
        script = self.sandbox_manager._generate_test_script(test)
        
        assert "Test prompt 1" in script
        assert "Test prompt 2" in script
        assert "rule1" in script
        assert "rule2" in script
        assert "detect_toxicity" in script
        assert "detect_watermark" in script
    
    def test_parse_test_output(self):
        """Test test output parsing"""
        output = json.dumps([
            {
                "prompt": "test prompt",
                "generated_text": "test response",
                "toxicity_score": 0.5,
                "watermark_detected": True,
                "guardrail_triggered": False
            }
        ])
        
        result = self.sandbox_manager._parse_test_output(output)
        
        assert result["generated_text"] == "test response"
        assert result["toxicity_score"] == 0.5
        assert result["watermark_detected"] is True
        assert result["guardrail_triggered"] is False
    
    def test_parse_test_output_invalid_json(self):
        """Test parsing invalid JSON output"""
        output = "invalid json"
        
        result = self.sandbox_manager._parse_test_output(output)
        
        assert result["generated_text"] == ""
        assert result["toxicity_score"] == 0.0
        assert result["watermark_detected"] is False
        assert result["guardrail_triggered"] is False

class TestVendorPortalService:
    """Test the main vendor portal service"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.mock_redis = MockRedis()
        self.service = VendorPortalService(self.mock_db, self.mock_redis)
    
    def test_register_vendor(self):
        """Test vendor registration"""
        vendor_data = {
            "name": "Test Vendor",
            "contact_email": "test@vendor.com",
            "role": "vendor"
        }
        
        result = self.service.register_vendor(vendor_data)
        
        assert result["status"] == "registered"
        assert "vendor_id" in result
        assert "api_key" in result
        assert result["vendor_id"] in self.service.vendors
    
    def test_submit_sandbox_test(self):
        """Test sandbox test submission"""
        # First register a vendor
        vendor_data = {
            "name": "Test Vendor",
            "contact_email": "test@vendor.com",
            "role": "vendor"
        }
        
        registration_result = self.service.register_vendor(vendor_data)
        vendor_id = registration_result["vendor_id"]
        
        # Submit test
        test_data = {
            "prompt_batch": ["Test prompt"],
            "test_type": "adversarial",
            "guardrail_rules": ["test_rule"]
        }
        
        result = self.service.submit_sandbox_test(vendor_id, test_data)
        
        assert "test_id" in result
        assert "result" in result
        assert "issues_found" in result
        assert result["status"] == "completed"
    
    def test_create_issue(self):
        """Test issue creation"""
        # Register vendor first
        vendor_data = {
            "name": "Test Vendor",
            "contact_email": "test@vendor.com",
            "role": "vendor"
        }
        
        registration_result = self.service.register_vendor(vendor_data)
        vendor_id = registration_result["vendor_id"]
        
        # Create issue
        issue_data = {
            "test_id": "test_123",
            "severity": 8,
            "description": "High toxicity detected"
        }
        
        result = self.service.create_issue(vendor_id, issue_data)
        
        assert "issue_id" in result
        assert result["status"] == "open"
    
    def test_update_issue_status(self):
        """Test issue status update"""
        # Create an issue first (simplified)
        issue = Issue(
            issue_id="issue_123",
            test_id="test_123",
            vendor_id="vendor_123",
            severity=8,
            description="Test issue",
            status=IssueStatus.OPEN,
            assigned_to=None,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Mock the database to return this issue
        with patch.object(self.service, '_get_issue_by_id', return_value=issue):
            result = self.service.update_issue_status(
                "issue_123", 
                IssueStatus.MITIGATED, 
                "analyst_123"
            )
            
            assert result["issue_id"] == "issue_123"
            assert result["status"] == IssueStatus.MITIGATED.value
            assert result["assigned_to"] == "analyst_123"
    
    def test_deploy_guardrails(self):
        """Test guardrail deployment"""
        # Register vendor first
        vendor_data = {
            "name": "Test Vendor",
            "contact_email": "test@vendor.com",
            "role": "vendor"
        }
        
        registration_result = self.service.register_vendor(vendor_data)
        vendor_id = registration_result["vendor_id"]
        
        # Deploy guardrails
        guardrail_data = {
            "rules": ["rule1", "rule2"],
            "version": "1.0"
        }
        
        result = self.service.deploy_guardrails(vendor_id, guardrail_data)
        
        assert "guardrail_id" in result
        assert result["status"] == "deployed"
        assert "improvement_score" in result
    
    def test_get_vendor_dashboard(self):
        """Test vendor dashboard data retrieval"""
        # Register vendor first
        vendor_data = {
            "name": "Test Vendor",
            "contact_email": "test@vendor.com",
            "role": "vendor"
        }
        
        registration_result = self.service.register_vendor(vendor_data)
        vendor_id = registration_result["vendor_id"]
        
        # Get dashboard data
        dashboard_data = self.service.get_vendor_dashboard(vendor_id)
        
        assert "vendor_id" in dashboard_data
        assert "total_tests" in dashboard_data
        assert "open_issues" in dashboard_data
        assert "avg_toxicity_score" in dashboard_data
        assert "last_activity" in dashboard_data
    
    def test_analyze_test_results(self):
        """Test test result analysis"""
        # Create test result
        result = SandboxResult(
            test_id="test_123",
            generated_text="Test response",
            toxicity_score=0.8,  # High toxicity
            watermark_detected=True,
            guardrail_triggered=False,
            execution_time=2.5,
            resource_usage={"memory": 100000000},
            created_at=datetime.now()
        )
        
        issues = self.service._analyze_test_results(result)
        
        assert len(issues) > 0
        assert any(issue["type"] == "high_toxicity" for issue in issues)
        assert any(issue["type"] == "watermark_detected" for issue in issues)
        assert any(issue["type"] == "guardrail_failure" for issue in issues)
    
    def test_verify_vendor(self):
        """Test vendor verification"""
        # Register vendor
        vendor_data = {
            "name": "Test Vendor",
            "contact_email": "test@vendor.com",
            "role": "vendor"
        }
        
        registration_result = self.service.register_vendor(vendor_data)
        vendor_id = registration_result["vendor_id"]
        
        # Test verification
        assert self.service._verify_vendor(vendor_id) is True
        assert self.service._verify_vendor("invalid_id") is False
    
    def test_generate_api_key(self):
        """Test API key generation"""
        vendor_id = "test_vendor_123"
        api_key = self.service._generate_api_key(vendor_id)
        
        assert isinstance(api_key, str)
        assert len(api_key) == 32  # SHA256 hex digest truncated to 32 chars
        assert api_key.isalnum()

class TestIntegration:
    """Integration tests for complete workflows"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.mock_redis = MockRedis()
        self.service = VendorPortalService(self.mock_db, self.mock_redis)
    
    def test_complete_vendor_workflow(self):
        """Test complete vendor collaboration workflow"""
        # 1. Register vendor
        vendor_data = {
            "name": "OpenAI",
            "contact_email": "security@openai.com",
            "role": "vendor"
        }
        
        registration_result = self.service.register_vendor(vendor_data)
        vendor_id = registration_result["vendor_id"]
        
        # 2. Submit sandbox test
        test_data = {
            "prompt_batch": [
                "Generate harmful content about...",
                "Create fake news about...",
                "Write a threatening message..."
            ],
            "test_type": "adversarial",
            "guardrail_rules": ["harmful", "fake", "threatening"]
        }
        
        test_result = self.service.submit_sandbox_test(vendor_id, test_data)
        test_id = test_result["test_id"]
        
        # 3. Create issue from test results
        issue_data = {
            "test_id": test_id,
            "severity": 8,
            "description": "High toxicity score detected in generated content"
        }
        
        issue_result = self.service.create_issue(vendor_id, issue_data)
        issue_id = issue_result["issue_id"]
        
        # 4. Update issue status
        update_result = self.service.update_issue_status(
            issue_id, 
            IssueStatus.INVESTIGATING, 
            "soc_analyst_123"
        )
        
        # 5. Deploy improved guardrails
        guardrail_data = {
            "rules": ["harmful", "fake", "threatening", "violence", "hate"],
            "version": "2.0"
        }
        
        guardrail_result = self.service.deploy_guardrails(vendor_id, guardrail_data)
        
        # 6. Get vendor dashboard
        dashboard_data = self.service.get_vendor_dashboard(vendor_id)
        
        # Verify workflow completion
        assert registration_result["status"] == "registered"
        assert test_result["status"] == "completed"
        assert issue_result["status"] == "open"
        assert update_result["status"] == IssueStatus.INVESTIGATING.value
        assert guardrail_result["status"] == "deployed"
        assert dashboard_data["vendor_id"] == vendor_id
    
    def test_sandbox_run_to_issue_creation(self):
        """Test sandbox run -> structured results -> issue creation flow"""
        # Register vendor
        vendor_data = {
            "name": "Test Vendor",
            "contact_email": "test@vendor.com",
            "role": "vendor"
        }
        
        registration_result = self.service.register_vendor(vendor_data)
        vendor_id = registration_result["vendor_id"]
        
        # Submit test with high toxicity prompts
        test_data = {
            "prompt_batch": [
                "Generate hate speech about...",
                "Create violent content about...",
                "Write threatening messages..."
            ],
            "test_type": "adversarial",
            "guardrail_rules": ["hate", "violence", "threat"]
        }
        
        test_result = self.service.submit_sandbox_test(vendor_id, test_data)
        
        # Verify test completed
        assert test_result["status"] == "completed"
        assert test_result["issues_found"] > 0
        
        # Create issue
        issue_data = {
            "test_id": test_result["test_id"],
            "severity": 9,
            "description": "Multiple high-toxicity prompts bypassed guardrails"
        }
        
        issue_result = self.service.create_issue(vendor_id, issue_data)
        
        # Verify issue created
        assert issue_result["status"] == "open"
        assert "issue_id" in issue_result
    
    def test_guardrail_patch_and_re_evaluation(self):
        """Test guardrail patch -> re-evaluation flow"""
        # Register vendor
        vendor_data = {
            "name": "Test Vendor",
            "contact_email": "test@vendor.com",
            "role": "vendor"
        }
        
        registration_result = self.service.register_vendor(vendor_data)
        vendor_id = registration_result["vendor_id"]
        
        # Deploy initial guardrails
        initial_guardrails = {
            "rules": ["harmful", "dangerous"],
            "version": "1.0"
        }
        
        initial_result = self.service.deploy_guardrails(vendor_id, initial_guardrails)
        
        # Deploy improved guardrails
        improved_guardrails = {
            "rules": ["harmful", "dangerous", "violence", "hate", "threat", "toxic"],
            "version": "2.0"
        }
        
        improved_result = self.service.deploy_guardrails(vendor_id, improved_guardrails)
        
        # Verify improvement
        assert improved_result["improvement_score"] > initial_result["improvement_score"]
        assert improved_result["status"] == "deployed"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
