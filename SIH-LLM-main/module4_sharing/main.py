#!/usr/bin/env python3
"""
Module 4: Cross-Border Intelligence Sharing - FastAPI Microservice
Federated intelligence-sharing service with blockchain-style ledger
"""

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import os
import logging
import psycopg2
import redis
from contextlib import asynccontextmanager

# Import our federation service
from federation_service import (
    FederationService, 
    FederationNode, 
    IntelligenceAlert, 
    AlertBlock,
    create_federation_schema
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security
security = HTTPBearer()

# Database and Redis connections
db_connection = None
redis_client = None
federation_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    global db_connection, redis_client, federation_service
    
    # Startup
    logger.info("Starting Module 4: Cross-Border Intelligence Sharing")
    
    # Initialize database connection
    try:
        db_connection = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "federation_db"),
            user=os.getenv("DB_USER", "federation_user"),
            password=os.getenv("DB_PASSWORD", "federation_pass")
        )
        logger.info("Database connection established")
        
        # Create schema
        create_federation_schema(db_connection)
        logger.info("Database schema created")
        
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        # Use mock for development
        db_connection = None
    
    # Initialize Redis connection
    try:
        redis_client = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=os.getenv("REDIS_PORT", "6379"),
            db=os.getenv("REDIS_DB", "0"),
            decode_responses=True
        )
        redis_client.ping()
        logger.info("Redis connection established")
        
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        # Use mock for development
        redis_client = None
    
    # Initialize federation service
    if db_connection and redis_client:
        federation_service = FederationService(db_connection, redis_client)
    else:
        # Use mock service for development
        from federation_service import MockDB, MockRedis
        federation_service = FederationService(MockDB(), MockRedis())
    
    logger.info("Federation service initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Module 4")
    if db_connection:
        db_connection.close()

# Create FastAPI app
app = FastAPI(
    title="Module 4: Cross-Border Intelligence Sharing",
    description="Federated intelligence-sharing service with blockchain-style ledger",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class NodeRegistrationRequest(BaseModel):
    name: str = Field(..., description="Node name")
    region: str = Field(..., description="Geographic region")
    public_key: str = Field(..., description="ECDSA public key")
    endpoint: str = Field(..., description="Node API endpoint")

class NodeJoinRequest(BaseModel):
    node_id: str = Field(..., description="Node ID")
    token: str = Field(..., description="JWT authentication token")

class AlertUploadRequest(BaseModel):
    threat_type: str = Field(..., description="Type of threat")
    severity: int = Field(..., ge=1, le=10, description="Threat severity (1-10)")
    content: str = Field(..., description="Alert content")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    access_policy: Dict[str, Any] = Field(default_factory=dict, description="Access control policy")

class AlertResponse(BaseModel):
    alert_id: str
    threat_type: str
    severity: int
    metadata: Dict[str, Any]
    content: Optional[str] = None  # Only included if access granted
    created_at: str
    expires_at: str

class LedgerResponse(BaseModel):
    ledger: List[Dict[str, Any]]
    integrity_verified: bool
    total_blocks: int

# Authentication dependency
async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token"""
    try:
        import jwt
        payload = jwt.decode(credentials.credentials, "federation_secret_key", algorithms=["HS256"])
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# API Endpoints

@app.post("/federation/register-node", response_model=Dict[str, Any])
async def register_node(request: NodeRegistrationRequest):
    """Register a new federation node"""
    try:
        node_data = {
            "name": request.name,
            "region": request.region,
            "public_key": request.public_key,
            "endpoint": request.endpoint
        }
        
        result = federation_service.register_node(node_data)
        logger.info(f"Node registered: {result['node_id']}")
        
        return result
        
    except Exception as e:
        logger.error(f"Node registration failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/federation/join", response_model=Dict[str, Any])
async def join_federation(request: NodeJoinRequest):
    """Join the federation network"""
    try:
        result = federation_service.join_federation(request.node_id, request.token)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        logger.info(f"Node {request.node_id} joined federation")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Federation join failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/federation/alerts/upload", response_model=Dict[str, Any])
async def upload_alert(
    request: AlertUploadRequest,
    authorization: str = Header(None)
):
    """Upload intelligence alert to federation"""
    try:
        # Extract node_id from JWT token
        import jwt
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, "federation_secret_key", algorithms=["HS256"])
        node_id = payload["node_id"]
        
        alert_data = {
            "threat_type": request.threat_type,
            "severity": request.severity,
            "content": request.content,
            "metadata": request.metadata,
            "access_policy": request.access_policy
        }
        
        result = federation_service.upload_alert(node_id, alert_data)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        logger.info(f"Alert uploaded: {result['alert_id']}")
        return result
        
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Alert upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/federation/alerts/{alert_id}", response_model=AlertResponse)
async def get_alert(
    alert_id: str,
    authorization: str = Header(None)
):
    """Get intelligence alert (metadata only, content requires ABAC permission)"""
    try:
        # Extract node_id from JWT token
        import jwt
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, "federation_secret_key", algorithms=["HS256"])
        requesting_node_id = payload["node_id"]
        
        result = federation_service.get_alert(alert_id, requesting_node_id)
        
        if "error" in result:
            if result["error"] == "Access denied":
                raise HTTPException(status_code=403, detail="Access denied")
            elif result["error"] == "Alert not found":
                raise HTTPException(status_code=404, detail="Alert not found")
            else:
                raise HTTPException(status_code=400, detail=result["error"])
        
        return AlertResponse(**result)
        
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Alert retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/federation/ledger", response_model=LedgerResponse)
async def get_ledger(authorization: str = Header(None)):
    """Get federation ledger"""
    try:
        # Extract node_id from JWT token
        import jwt
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, "federation_secret_key", algorithms=["HS256"])
        requesting_node_id = payload["node_id"]
        
        result = federation_service.get_ledger(requesting_node_id)
        
        if "error" in result:
            raise HTTPException(status_code=401, detail=result["error"])
        
        return LedgerResponse(**result)
        
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ledger retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Module 4: Cross-Border Intelligence Sharing",
        "timestamp": datetime.now().isoformat(),
        "database_connected": db_connection is not None,
        "redis_connected": redis_client is not None
    }

@app.get("/metrics")
async def get_metrics():
    """Prometheus metrics endpoint"""
    try:
        # Get basic metrics
        metrics = {
            "federation_nodes_total": len(federation_service.nodes),
            "alerts_total": 0,  # Would query database
            "ledger_blocks_total": 0,  # Would query database
            "ledger_integrity_verified": federation_service.ledger.verify_blockchain()
        }
        
        return metrics
        
    except Exception as e:
        logger.error(f"Metrics collection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"error": "Endpoint not found", "detail": str(exc)}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    logger.error(f"Internal server error: {exc}")
    return {"error": "Internal server error", "detail": "An unexpected error occurred"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8004,
        reload=True,
        log_level="info"
    )
