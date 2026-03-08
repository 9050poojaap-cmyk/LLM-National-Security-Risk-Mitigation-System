#!/usr/bin/env python3
"""
Module 4: Cross-Border Intelligence Sharing
Federated intelligence-sharing service with blockchain-style ledger
"""

import hashlib
import hmac
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import jwt
import redis
import psycopg2
from psycopg2.extras import RealDictCursor
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import uuid

class AlertStatus(Enum):
    NEW = "new"
    INVESTIGATING = "investigating"
    MITIGATED = "mitigated"
    CLOSED = "closed"

@dataclass
class FederationNode:
    node_id: str
    name: str
    region: str
    public_key: str
    endpoint: str
    status: str = "active"
    created_at: datetime = None
    last_seen: datetime = None

@dataclass
class AlertBlock:
    prev_hash: str
    timestamp: str
    alert_hash: str
    uploader_node_id: str
    signature: str
    block_id: str = None

@dataclass
class IntelligenceAlert:
    alert_id: str
    node_id: str
    threat_type: str
    severity: int
    metadata: Dict[str, Any]
    encrypted_content: str
    access_policy: Dict[str, Any]
    created_at: datetime
    expires_at: datetime

class FederationLedger:
    """Blockchain-style ledger for intelligence sharing"""
    
    def __init__(self, db_connection):
        self.db = db_connection
        self.encryption_key = self._generate_encryption_key()
        
    def _generate_encryption_key(self) -> bytes:
        """Generate encryption key for sensitive data"""
        password = b"national_security_key_2024"
        salt = b"federation_salt"
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(password))
    
    def create_block(self, alert_data: Dict[str, Any], uploader_node_id: str) -> AlertBlock:
        """Create a new block in the ledger"""
        # Generate alert hash
        alert_content = json.dumps(alert_data, sort_keys=True)
        alert_hash = hashlib.sha256(alert_content.encode()).hexdigest()
        
        # Get previous block hash
        prev_hash = self._get_latest_block_hash()
        
        # Create block
        block_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        # Create signature
        signature_data = f"{prev_hash}{timestamp}{alert_hash}{uploader_node_id}"
        signature = hmac.new(
            self.encryption_key,
            signature_data.encode(),
            hashlib.sha256
        ).hexdigest()
        
        block = AlertBlock(
            prev_hash=prev_hash,
            timestamp=timestamp,
            alert_hash=alert_hash,
            uploader_node_id=uploader_node_id,
            signature=signature,
            block_id=block_id
        )
        
        # Store block in database
        self._store_block(block)
        
        return block
    
    def _get_latest_block_hash(self) -> str:
        """Get hash of the latest block"""
        with self.db.cursor() as cursor:
            cursor.execute("""
                SELECT alert_hash FROM federation_ledger 
                ORDER BY timestamp DESC LIMIT 1
            """)
            result = cursor.fetchone()
            return result[0] if result else "genesis"
    
    def _store_block(self, block: AlertBlock):
        """Store block in database"""
        with self.db.cursor() as cursor:
            cursor.execute("""
                INSERT INTO federation_ledger 
                (block_id, prev_hash, timestamp, alert_hash, uploader_node_id, signature)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                block.block_id, block.prev_hash, block.timestamp,
                block.alert_hash, block.uploader_node_id, block.signature
            ))
            self.db.commit()
    
    def verify_blockchain(self) -> bool:
        """Verify blockchain integrity"""
        with self.db.cursor() as cursor:
            cursor.execute("""
                SELECT prev_hash, timestamp, alert_hash, uploader_node_id, signature
                FROM federation_ledger ORDER BY timestamp
            """)
            blocks = cursor.fetchall()
            
            prev_hash = "genesis"
            for block in blocks:
                # Verify hash chain
                if block[0] != prev_hash:
                    return False
                
                # Verify signature
                signature_data = f"{block[0]}{block[1]}{block[2]}{block[3]}"
                expected_signature = hmac.new(
                    self.encryption_key,
                    signature_data.encode(),
                    hashlib.sha256
                ).hexdigest()
                
                if block[4] != expected_signature:
                    return False
                
                prev_hash = block[2]
            
            return True

class FederationService:
    """Main federation service for cross-border intelligence sharing"""
    
    def __init__(self, db_connection, redis_client):
        self.db = db_connection
        self.redis = redis_client
        self.ledger = FederationLedger(db_connection)
        self.nodes = {}  # In-memory node registry
        
    def register_node(self, node_data: Dict[str, Any]) -> Dict[str, Any]:
        """Register a new federation node"""
        node_id = str(uuid.uuid4())
        
        node = FederationNode(
            node_id=node_id,
            name=node_data["name"],
            region=node_data["region"],
            public_key=node_data["public_key"],
            endpoint=node_data["endpoint"],
            created_at=datetime.now(),
            last_seen=datetime.now()
        )
        
        # Store in database
        with self.db.cursor() as cursor:
            cursor.execute("""
                INSERT INTO federation_nodes 
                (node_id, name, region, public_key, endpoint, status, created_at, last_seen)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                node.node_id, node.name, node.region, node.public_key,
                node.endpoint, node.status, node.created_at, node.last_seen
            ))
            self.db.commit()
        
        # Store in memory
        self.nodes[node_id] = node
        
        # Generate JWT token for the node
        token = self._generate_node_token(node_id)
        
        return {
            "node_id": node_id,
            "token": token,
            "status": "registered",
            "message": "Node registered successfully"
        }
    
    def join_federation(self, node_id: str, token: str) -> Dict[str, Any]:
        """Join the federation network"""
        if not self._verify_node_token(node_id, token):
            return {"error": "Invalid token"}
        
        # Update node status
        with self.db.cursor() as cursor:
            cursor.execute("""
                UPDATE federation_nodes 
                SET status = 'active', last_seen = %s
                WHERE node_id = %s
            """, (datetime.now(), node_id))
            self.db.commit()
        
        # Get federation info
        federation_info = self._get_federation_info()
        
        return {
            "status": "joined",
            "federation_info": federation_info,
            "message": "Successfully joined federation"
        }
    
    def upload_alert(self, node_id: str, alert_data: Dict[str, Any]) -> Dict[str, Any]:
        """Upload intelligence alert to federation"""
        # Verify node is registered
        if node_id not in self.nodes:
            return {"error": "Node not registered"}
        
        # Encrypt sensitive content
        encrypted_content = self._encrypt_content(alert_data.get("content", ""))
        
        # Create alert
        alert_id = str(uuid.uuid4())
        alert = IntelligenceAlert(
            alert_id=alert_id,
            node_id=node_id,
            threat_type=alert_data["threat_type"],
            severity=alert_data["severity"],
            metadata=alert_data.get("metadata", {}),
            encrypted_content=encrypted_content,
            access_policy=alert_data.get("access_policy", {}),
            created_at=datetime.now(),
            expires_at=datetime.now() + timedelta(days=30)
        )
        
        # Store alert in database
        self._store_alert(alert)
        
        # Create blockchain block
        block = self.ledger.create_block(alert_data, node_id)
        
        # Notify other nodes
        self._notify_nodes(alert_id, alert_data["threat_type"])
        
        return {
            "alert_id": alert_id,
            "block_id": block.block_id,
            "status": "uploaded",
            "message": "Alert uploaded successfully"
        }
    
    def get_alert(self, alert_id: str, requesting_node_id: str) -> Dict[str, Any]:
        """Get intelligence alert"""
        # Check access permissions
        if not self._check_access_permission(alert_id, requesting_node_id):
            return {"error": "Access denied"}
        
        # Get alert from database
        alert = self._get_alert_by_id(alert_id)
        if not alert:
            return {"error": "Alert not found"}
        
        # Decrypt content
        decrypted_content = self._decrypt_content(alert.encrypted_content)
        
        return {
            "alert_id": alert.alert_id,
            "threat_type": alert.threat_type,
            "severity": alert.severity,
            "metadata": alert.metadata,
            "content": decrypted_content,
            "created_at": alert.created_at.isoformat(),
            "expires_at": alert.expires_at.isoformat()
        }
    
    def get_ledger(self, requesting_node_id: str) -> Dict[str, Any]:
        """Get federation ledger"""
        if requesting_node_id not in self.nodes:
            return {"error": "Unauthorized"}
        
        with self.db.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT block_id, prev_hash, timestamp, alert_hash, uploader_node_id, signature
                FROM federation_ledger 
                ORDER BY timestamp DESC LIMIT 100
            """)
            blocks = cursor.fetchall()
        
        return {
            "ledger": [dict(block) for block in blocks],
            "integrity_verified": self.ledger.verify_blockchain(),
            "total_blocks": len(blocks)
        }
    
    def _generate_node_token(self, node_id: str) -> str:
        """Generate JWT token for node authentication"""
        payload = {
            "node_id": node_id,
            "exp": datetime.utcnow() + timedelta(days=30),
            "iat": datetime.utcnow()
        }
        return jwt.encode(payload, "federation_secret_key", algorithm="HS256")
    
    def _verify_node_token(self, node_id: str, token: str) -> bool:
        """Verify node JWT token"""
        try:
            payload = jwt.decode(token, "federation_secret_key", algorithms=["HS256"])
            return payload["node_id"] == node_id
        except jwt.InvalidTokenError:
            return False
    
    def _encrypt_content(self, content: str) -> str:
        """Encrypt sensitive content"""
        f = Fernet(self.ledger.encryption_key)
        encrypted = f.encrypt(content.encode())
        return base64.b64encode(encrypted).decode()
    
    def _decrypt_content(self, encrypted_content: str) -> str:
        """Decrypt sensitive content"""
        f = Fernet(self.ledger.encryption_key)
        encrypted = base64.b64decode(encrypted_content.encode())
        return f.decrypt(encrypted).decode()
    
    def _store_alert(self, alert: IntelligenceAlert):
        """Store alert in database"""
        with self.db.cursor() as cursor:
            cursor.execute("""
                INSERT INTO intelligence_alerts 
                (alert_id, node_id, threat_type, severity, metadata, encrypted_content, 
                 access_policy, created_at, expires_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                alert.alert_id, alert.node_id, alert.threat_type, alert.severity,
                json.dumps(alert.metadata), alert.encrypted_content,
                json.dumps(alert.access_policy), alert.created_at, alert.expires_at
            ))
            self.db.commit()
    
    def _get_alert_by_id(self, alert_id: str) -> Optional[IntelligenceAlert]:
        """Get alert by ID"""
        with self.db.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT * FROM intelligence_alerts WHERE alert_id = %s
            """, (alert_id,))
            result = cursor.fetchone()
            
            if result:
                return IntelligenceAlert(
                    alert_id=result["alert_id"],
                    node_id=result["node_id"],
                    threat_type=result["threat_type"],
                    severity=result["severity"],
                    metadata=json.loads(result["metadata"]),
                    encrypted_content=result["encrypted_content"],
                    access_policy=json.loads(result["access_policy"]),
                    created_at=result["created_at"],
                    expires_at=result["expires_at"]
                )
            return None
    
    def _check_access_permission(self, alert_id: str, requesting_node_id: str) -> bool:
        """Check if node has access to alert"""
        alert = self._get_alert_by_id(alert_id)
        if not alert:
            return False
        
        # Simple access control - can be extended with ABAC
        access_policy = alert.access_policy
        if "public" in access_policy.get("access_levels", []):
            return True
        
        if requesting_node_id in access_policy.get("allowed_nodes", []):
            return True
        
        return False
    
    def _notify_nodes(self, alert_id: str, threat_type: str):
        """Notify other nodes about new alert"""
        # Store notification in Redis for real-time updates
        notification = {
            "alert_id": alert_id,
            "threat_type": threat_type,
            "timestamp": datetime.now().isoformat()
        }
        self.redis.publish("federation_alerts", json.dumps(notification))
    
    def _get_federation_info(self) -> Dict[str, Any]:
        """Get federation information"""
        with self.db.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM federation_nodes WHERE status = 'active'")
            active_nodes = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM intelligence_alerts")
            total_alerts = cursor.fetchone()[0]
        
        return {
            "active_nodes": active_nodes,
            "total_alerts": total_alerts,
            "federation_id": "national_cyber_defense_shield",
            "version": "1.0.0"
        }

# Database schema creation
def create_federation_schema(db_connection):
    """Create database schema for federation"""
    with db_connection.cursor() as cursor:
        # Federation nodes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS federation_nodes (
                node_id VARCHAR(36) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                region VARCHAR(100) NOT NULL,
                public_key TEXT NOT NULL,
                endpoint VARCHAR(255) NOT NULL,
                status VARCHAR(50) DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Intelligence alerts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS intelligence_alerts (
                alert_id VARCHAR(36) PRIMARY KEY,
                node_id VARCHAR(36) NOT NULL,
                threat_type VARCHAR(100) NOT NULL,
                severity INTEGER NOT NULL,
                metadata JSONB,
                encrypted_content TEXT NOT NULL,
                access_policy JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                FOREIGN KEY (node_id) REFERENCES federation_nodes(node_id)
            )
        """)
        
        # Federation ledger table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS federation_ledger (
                block_id VARCHAR(36) PRIMARY KEY,
                prev_hash VARCHAR(64) NOT NULL,
                timestamp TIMESTAMP NOT NULL,
                alert_hash VARCHAR(64) NOT NULL,
                uploader_node_id VARCHAR(36) NOT NULL,
                signature VARCHAR(64) NOT NULL,
                FOREIGN KEY (uploader_node_id) REFERENCES federation_nodes(node_id)
            )
        """)
        
        db_connection.commit()

# Example usage and testing
if __name__ == "__main__":
    # Mock database connection for testing
    class MockDB:
        def cursor(self, cursor_factory=None):
            return MockCursor()
        def commit(self):
            pass
    
    class MockCursor:
        def execute(self, query, params=None):
            pass
        def fetchone(self):
            return None
        def fetchall(self):
            return []
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
    
    # Mock Redis client
    class MockRedis:
        def publish(self, channel, message):
            pass
    
    # Test federation service
    db = MockDB()
    redis_client = MockRedis()
    
    federation = FederationService(db, redis_client)
    
    # Test node registration
    node_data = {
        "name": "USA_Cyber_Command",
        "region": "North_America",
        "public_key": "mock_public_key",
        "endpoint": "https://usa-cyber.gov/api"
    }
    
    result = federation.register_node(node_data)
    print("Node registration:", result)
    
    # Test alert upload
    alert_data = {
        "threat_type": "ai_generated_disinformation",
        "severity": 8,
        "content": "Suspicious AI-generated content detected",
        "metadata": {"source": "social_media", "platform": "twitter"},
        "access_policy": {"access_levels": ["public"], "allowed_nodes": []}
    }
    
    upload_result = federation.upload_alert(result["node_id"], alert_data)
    print("Alert upload:", upload_result)
    
    print("✅ Module 4: Cross-Border Intelligence Sharing - Implementation Complete!")

