#!/usr/bin/env python3
"""
Module 4: Cross-Border Intelligence Sharing - Unit Tests
"""

import pytest
import json
import jwt
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
import sys
import os

# Add the module path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from federation_service import (
    FederationService, 
    FederationLedger, 
    FederationNode, 
    IntelligenceAlert,
    AlertBlock,
    MockDB,
    MockRedis
)

class TestFederationLedger:
    """Test the blockchain-style ledger functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.ledger = FederationLedger(self.mock_db)
    
    def test_create_block(self):
        """Test block creation"""
        alert_data = {"content": "test alert", "severity": 5}
        uploader_node_id = "test_node_123"
        
        block = self.ledger.create_block(alert_data, uploader_node_id)
        
        assert block.block_id is not None
        assert block.prev_hash == "genesis"  # First block
        assert block.uploader_node_id == uploader_node_id
        assert block.signature is not None
        assert block.timestamp is not None
    
    def test_blockchain_verification(self):
        """Test blockchain integrity verification"""
        # Create multiple blocks
        alert_data1 = {"content": "alert 1", "severity": 5}
        alert_data2 = {"content": "alert 2", "severity": 7}
        
        block1 = self.ledger.create_block(alert_data1, "node1")
        block2 = self.ledger.create_block(alert_data2, "node2")
        
        # Verify blockchain integrity
        is_valid = self.ledger.verify_blockchain()
        assert is_valid
    
    def test_encryption_key_generation(self):
        """Test encryption key generation"""
        key = self.ledger._generate_encryption_key()
        assert isinstance(key, bytes)
        assert len(key) == 44  # Base64 encoded 32 bytes

class TestFederationService:
    """Test the main federation service"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.mock_redis = MockRedis()
        self.service = FederationService(self.mock_db, self.mock_redis)
    
    def test_register_node(self):
        """Test node registration"""
        node_data = {
            "name": "Test Node",
            "region": "Test Region",
            "public_key": "test_public_key",
            "endpoint": "https://test.example.com/api"
        }
        
        result = self.service.register_node(node_data)
        
        assert result["status"] == "registered"
        assert "node_id" in result
        assert "token" in result
        assert result["node_id"] in self.service.nodes
    
    def test_join_federation(self):
        """Test joining federation"""
        # First register a node
        node_data = {
            "name": "Test Node",
            "region": "Test Region",
            "public_key": "test_public_key",
            "endpoint": "https://test.example.com/api"
        }
        
        registration_result = self.service.register_node(node_data)
        node_id = registration_result["node_id"]
        token = registration_result["token"]
        
        # Join federation
        result = self.service.join_federation(node_id, token)
        
        assert result["status"] == "joined"
        assert "federation_info" in result
    
    def test_upload_alert(self):
        """Test alert upload"""
        # Register node first
        node_data = {
            "name": "Test Node",
            "region": "Test Region",
            "public_key": "test_public_key",
            "endpoint": "https://test.example.com/api"
        }
        
        registration_result = self.service.register_node(node_data)
        node_id = registration_result["node_id"]
        
        # Upload alert
        alert_data = {
            "threat_type": "ai_generated_disinformation",
            "severity": 8,
            "content": "Suspicious AI-generated content detected",
            "metadata": {"source": "social_media"},
            "access_policy": {"access_levels": ["public"]}
        }
        
        result = self.service.upload_alert(node_id, alert_data)
        
        assert result["status"] == "uploaded"
        assert "alert_id" in result
        assert "block_id" in result
    
    def test_get_ledger(self):
        """Test ledger retrieval"""
        # Register node first
        node_data = {
            "name": "Test Node",
            "region": "Test Region",
            "public_key": "test_public_key",
            "endpoint": "https://test.example.com/api"
        }
        
        registration_result = self.service.register_node(node_data)
        node_id = registration_result["node_id"]
        
        # Get ledger
        result = self.service.get_ledger(node_id)
        
        assert "ledger" in result
        assert "integrity_verified" in result
        assert "total_blocks" in result
        assert isinstance(result["ledger"], list)
    
    def test_access_control(self):
        """Test ABAC access control"""
        # Register node
        node_data = {
            "name": "Test Node",
            "region": "Test Region",
            "public_key": "test_public_key",
            "endpoint": "https://test.example.com/api"
        }
        
        registration_result = self.service.register_node(node_data)
        node_id = registration_result["node_id"]
        
        # Upload alert with restricted access
        alert_data = {
            "threat_type": "classified_threat",
            "severity": 9,
            "content": "Classified information",
            "metadata": {"classification": "top_secret"},
            "access_policy": {
                "access_levels": ["restricted"],
                "allowed_nodes": [node_id]
            }
        }
        
        upload_result = self.service.upload_alert(node_id, alert_data)
        alert_id = upload_result["alert_id"]
        
        # Test access granted for authorized node
        result = self.service.get_alert(alert_id, node_id)
        assert "content" in result
        assert result["content"] == "Classified information"
        
        # Test access denied for unauthorized node
        unauthorized_result = self.service.get_alert(alert_id, "unauthorized_node")
        assert "error" in unauthorized_result
        assert unauthorized_result["error"] == "Access denied"
    
    def test_deduplication(self):
        """Test deduplication of identical alerts"""
        # Register node
        node_data = {
            "name": "Test Node",
            "region": "Test Region",
            "public_key": "test_public_key",
            "endpoint": "https://test.example.com/api"
        }
        
        registration_result = self.service.register_node(node_data)
        node_id = registration_result["node_id"]
        
        # Upload same alert twice
        alert_data = {
            "threat_type": "duplicate_test",
            "severity": 5,
            "content": "Identical content",
            "metadata": {"test": "duplicate"},
            "access_policy": {"access_levels": ["public"]}
        }
        
        result1 = self.service.upload_alert(node_id, alert_data)
        result2 = self.service.upload_alert(node_id, alert_data)
        
        # Should return existing alert_id for duplicate
        assert result1["alert_id"] == result2["alert_id"]
    
    def test_jwt_token_generation(self):
        """Test JWT token generation and verification"""
        node_id = "test_node_123"
        
        # Generate token
        token = self.service._generate_node_token(node_id)
        assert isinstance(token, str)
        
        # Verify token
        is_valid = self.service._verify_node_token(node_id, token)
        assert is_valid
        
        # Test invalid token
        is_invalid = self.service._verify_node_token(node_id, "invalid_token")
        assert not is_invalid
    
    def test_encryption_decryption(self):
        """Test content encryption and decryption"""
        original_content = "Sensitive information that needs encryption"
        
        # Encrypt content
        encrypted = self.service._encrypt_content(original_content)
        assert isinstance(encrypted, str)
        assert encrypted != original_content
        
        # Decrypt content
        decrypted = self.service._decrypt_content(encrypted)
        assert decrypted == original_content

class TestIntegration:
    """Integration tests for complete workflows"""
    
    def setup_method(self):
        """Setup test environment"""
        self.mock_db = MockDB()
        self.mock_redis = MockRedis()
        self.service = FederationService(self.mock_db, self.mock_redis)
    
    def test_complete_workflow(self):
        """Test complete federation workflow"""
        # 1. Register multiple nodes
        node1_data = {
            "name": "USA Cyber Command",
            "region": "North America",
            "public_key": "usa_public_key",
            "endpoint": "https://usa-cyber.gov/api"
        }
        
        node2_data = {
            "name": "EU Cyber Agency",
            "region": "Europe",
            "public_key": "eu_public_key",
            "endpoint": "https://eu-cyber.eu/api"
        }
        
        node1_result = self.service.register_node(node1_data)
        node2_result = self.service.register_node(node2_data)
        
        # 2. Join federation
        join1_result = self.service.join_federation(
            node1_result["node_id"], 
            node1_result["token"]
        )
        join2_result = self.service.join_federation(
            node2_result["node_id"], 
            node2_result["token"]
        )
        
        assert join1_result["status"] == "joined"
        assert join2_result["status"] == "joined"
        
        # 3. Upload alerts
        alert1_data = {
            "threat_type": "ai_generated_phishing",
            "severity": 8,
            "content": "AI-generated phishing campaign detected",
            "metadata": {"platform": "email", "target": "financial"},
            "access_policy": {"access_levels": ["public"]}
        }
        
        alert2_data = {
            "threat_type": "coordinated_disinformation",
            "severity": 9,
            "content": "Coordinated disinformation campaign",
            "metadata": {"platform": "social_media", "target": "election"},
            "access_policy": {"access_levels": ["restricted"], "allowed_nodes": [node1_result["node_id"]]}
        }
        
        alert1_result = self.service.upload_alert(node1_result["node_id"], alert1_data)
        alert2_result = self.service.upload_alert(node2_result["node_id"], alert2_data)
        
        # 4. Retrieve alerts
        retrieved_alert1 = self.service.get_alert(alert1_result["alert_id"], node1_result["node_id"])
        retrieved_alert2 = self.service.get_alert(alert2_result["alert_id"], node1_result["node_id"])
        
        assert retrieved_alert1["threat_type"] == "ai_generated_phishing"
        assert retrieved_alert2["threat_type"] == "coordinated_disinformation"
        
        # 5. Get ledger
        ledger_result = self.service.get_ledger(node1_result["node_id"])
        assert ledger_result["total_blocks"] >= 2
        assert ledger_result["integrity_verified"] is True
        
        # 6. Test cross-node access
        # Node2 should not access restricted alert from Node1
        restricted_access = self.service.get_alert(alert2_result["alert_id"], node2_result["node_id"])
        assert "error" in restricted_access
        assert restricted_access["error"] == "Access denied"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
