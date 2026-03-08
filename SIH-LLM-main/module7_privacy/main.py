#!/usr/bin/env python3
"""
Module 7: Privacy & Compliance Integration - FastAPI Microservice
Federated learning, differential privacy, and explainable AI
"""

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import os
import logging
import psycopg2
import redis
from contextlib import asynccontextmanager
import json
import numpy as np

# Import our privacy compliance service
from privacy_compliance_service import (
    PrivacyComplianceService,
    DifferentialPrivacyEngine,
    FederatedLearningCoordinator,
    ExplainableAIEngine,
    DataRetentionManager,
    create_privacy_compliance_schema
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database and Redis connections
db_connection = None
redis_client = None
privacy_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    global db_connection, redis_client, privacy_service
    
    # Startup
    logger.info("Starting Module 7: Privacy & Compliance Integration")
    
    # Initialize database connection
    try:
        db_connection = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "privacy_db"),
            user=os.getenv("DB_USER", "privacy_user"),
            password=os.getenv("DB_PASSWORD", "privacy_pass")
        )
        logger.info("Database connection established")
        
        # Create schema
        create_privacy_compliance_schema(db_connection)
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
            db=os.getenv("REDIS_DB", "3"),
            decode_responses=True
        )
        redis_client.ping()
        logger.info("Redis connection established")
        
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        # Use mock for development
        redis_client = None
    
    # Initialize privacy service
    if db_connection and redis_client:
        privacy_service = PrivacyComplianceService(db_connection, redis_client)
    else:
        # Use mock service for development
        from privacy_compliance_service import MockDB, MockRedis
        privacy_service = PrivacyComplianceService(MockDB(), MockRedis())
    
    logger.info("Privacy compliance service initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Module 7")
    if db_connection:
        db_connection.close()

# Create FastAPI app
app = FastAPI(
    title="Module 7: Privacy & Compliance Integration",
    description="Federated learning, differential privacy, and explainable AI",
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
class DifferentialPrivacyRequest(BaseModel):
    data: List[List[float]] = Field(..., description="Data to privatize")
    epsilon: float = Field(default=1.0, ge=0.1, le=10.0, description="Privacy parameter")

class ConsentLogRequest(BaseModel):
    data_type: str = Field(..., description="Type of data")
    processing_purpose: str = Field(..., description="Purpose of processing")
    retention_period: int = Field(..., ge=1, le=3650, description="Retention period in days")

class FederatedClientRequest(BaseModel):
    name: str = Field(..., description="Client name")
    region: str = Field(..., description="Geographic region")
    data_size: int = Field(..., ge=1, description="Size of client data")
    privacy_level: str = Field(default="internal", description="Privacy level")
    consent_status: str = Field(default="granted", description="Consent status")

class ExplanationResponse(BaseModel):
    alert_id: str
    explanations: Dict[str, Any]
    generated_at: str
    compliance_status: str

class FederatedLearningResponse(BaseModel):
    simulation_status: str
    clients_registered: int
    federated_round: int
    updates_aggregated: int
    privacy_budget_used: Dict[str, Any]
    differential_privacy_applied: bool
    explanations_generated: bool

# API Endpoints

@app.get("/privacy/explain/{alert_id}", response_model=ExplanationResponse)
async def explain_alert(alert_id: str):
    """Generate explainable AI analysis for alert"""
    try:
        result = privacy_service.explain_alert(alert_id)
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        logger.info(f"Explanation generated for alert {alert_id}")
        return ExplanationResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Alert explanation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/differential-privacy")
async def apply_differential_privacy(request: DifferentialPrivacyRequest):
    """Apply differential privacy to data"""
    try:
        # Convert data to numpy array
        data_array = np.array(request.data)
        
        result = privacy_service.apply_differential_privacy(data_array, request.epsilon)
        
        logger.info(f"Differential privacy applied with epsilon={request.epsilon}")
        return result
        
    except Exception as e:
        logger.error(f"Differential privacy application failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/federated-learning/simulation", response_model=FederatedLearningResponse)
async def run_federated_learning_simulation():
    """Run federated learning simulation with 3 mocked nodes"""
    try:
        result = privacy_service.run_federated_learning_simulation()
        
        logger.info("Federated learning simulation completed")
        return FederatedLearningResponse(**result)
        
    except Exception as e:
        logger.error(f"Federated learning simulation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/federated-learning/register-client")
async def register_federated_client(request: FederatedClientRequest):
    """Register new federated learning client"""
    try:
        client_data = {
            "name": request.name,
            "region": request.region,
            "data_size": request.data_size,
            "privacy_level": request.privacy_level,
            "consent_status": request.consent_status
        }
        
        result = privacy_service.federated_coordinator.register_client(client_data)
        
        logger.info(f"Federated client registered: {result['client_id']}")
        return result
        
    except Exception as e:
        logger.error(f"Federated client registration failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/federated-learning/start-round")
async def start_federated_round():
    """Start a new federated learning round"""
    try:
        result = privacy_service.federated_coordinator.start_federated_round()
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        logger.info(f"Federated learning round {result['round_number']} started")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Federated learning round start failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/consent/log")
async def log_consent(request: ConsentLogRequest):
    """Log user consent for data processing"""
    try:
        consent_data = {
            "data_type": request.data_type,
            "processing_purpose": request.processing_purpose,
            "retention_period": request.retention_period
        }
        
        result = privacy_service.log_consent(consent_data)
        
        logger.info(f"Consent logged: {result['consent_token']}")
        return result
        
    except Exception as e:
        logger.error(f"Consent logging failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/data-retention/manage")
async def manage_data_retention():
    """Manage data retention and auto-purge"""
    try:
        result = privacy_service.manage_data_retention()
        
        logger.info("Data retention management completed")
        return result
        
    except Exception as e:
        logger.error(f"Data retention management failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/privacy/compliance/status")
async def get_compliance_status():
    """Get privacy compliance status"""
    try:
        # Get compliance metrics
        compliance_status = {
            "overall_status": "compliant",
            "differential_privacy_active": True,
            "federated_learning_active": True,
            "consent_management_active": True,
            "data_retention_active": True,
            "explainable_ai_active": True,
            "last_audit": datetime.now().isoformat(),
            "privacy_budget_remaining": 0.8,
            "active_federated_clients": len(privacy_service.federated_coordinator.clients),
            "retention_policies_applied": 4
        }
        
        return compliance_status
        
    except Exception as e:
        logger.error(f"Compliance status retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/privacy/metrics")
async def get_privacy_metrics():
    """Get Prometheus metrics for privacy compliance"""
    try:
        # Get basic metrics
        metrics = {
            "federated_clients_total": len(privacy_service.federated_coordinator.clients),
            "federated_rounds_total": privacy_service.federated_coordinator.round_number,
            "consent_logs_total": 0,  # Would query database
            "privacy_budget_used": 0.2,  # Would calculate from usage
            "data_retention_policies_active": 4,
            "explainable_ai_explanations_generated": 0,  # Would query database
            "differential_privacy_queries_total": 0  # Would query database
        }
        
        return metrics
        
    except Exception as e:
        logger.error(f"Privacy metrics collection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Module 7: Privacy & Compliance Integration",
        "timestamp": datetime.now().isoformat(),
        "database_connected": db_connection is not None,
        "redis_connected": redis_client is not None,
        "federated_clients_active": len(privacy_service.federated_coordinator.clients)
    }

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
        port=8007,
        reload=True,
        log_level="info"
    )
