#!/usr/bin/env python3
"""
Module 6: Vendor Collaboration & Red-Teaming - FastAPI Microservice
Vendor portal with sandbox testing and issue management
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

# Import our vendor portal service
from vendor_portal_service import (
    VendorPortalService,
    VendorRole,
    IssueStatus,
    create_vendor_portal_schema
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database and Redis connections
db_connection = None
redis_client = None
vendor_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    global db_connection, redis_client, vendor_service
    
    # Startup
    logger.info("Starting Module 6: Vendor Collaboration & Red-Teaming")
    
    # Initialize database connection
    try:
        db_connection = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "vendor_db"),
            user=os.getenv("DB_USER", "vendor_user"),
            password=os.getenv("DB_PASSWORD", "vendor_pass")
        )
        logger.info("Database connection established")
        
        # Create schema
        create_vendor_portal_schema(db_connection)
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
            db=os.getenv("REDIS_DB", "2"),
            decode_responses=True
        )
        redis_client.ping()
        logger.info("Redis connection established")
        
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        # Use mock for development
        redis_client = None
    
    # Initialize vendor service
    if db_connection and redis_client:
        vendor_service = VendorPortalService(db_connection, redis_client)
    else:
        # Use mock service for development
        from vendor_portal_service import MockDB, MockRedis
        vendor_service = VendorPortalService(MockDB(), MockRedis())
    
    logger.info("Vendor portal service initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Module 6")
    if db_connection:
        db_connection.close()

# Create FastAPI app
app = FastAPI(
    title="Module 6: Vendor Collaboration & Red-Teaming",
    description="Vendor portal with sandbox testing and issue management",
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
class VendorRegistrationRequest(BaseModel):
    name: str = Field(..., description="Vendor name")
    contact_email: str = Field(..., description="Contact email")
    role: str = Field(default="vendor", description="Vendor role")

class SandboxTestRequest(BaseModel):
    prompt_batch: List[str] = Field(..., description="List of adversarial prompts")
    test_type: str = Field(default="adversarial", description="Type of test")
    guardrail_rules: List[str] = Field(default_factory=list, description="Guardrail rules to test")

class IssueCreationRequest(BaseModel):
    test_id: str = Field(..., description="Test ID that generated the issue")
    severity: int = Field(..., ge=1, le=10, description="Issue severity (1-10)")
    description: str = Field(..., description="Issue description")

class IssueUpdateRequest(BaseModel):
    status: str = Field(..., description="New issue status")
    assigned_to: Optional[str] = Field(None, description="Assigned analyst")

class GuardrailDeploymentRequest(BaseModel):
    rules: List[str] = Field(..., description="Guardrail rules")
    version: str = Field(default="1.0", description="Guardrail version")

class SandboxTestResponse(BaseModel):
    test_id: str
    result: Dict[str, Any]
    issues_found: int
    status: str

class IssueResponse(BaseModel):
    issue_id: str
    test_id: str
    vendor_id: str
    severity: int
    description: str
    status: str
    assigned_to: Optional[str]
    created_at: str
    updated_at: str

# Authentication dependency
async def verify_vendor_api_key(api_key: str = Header(None)):
    """Verify vendor API key"""
    if not api_key:
        raise HTTPException(status_code=401, detail="API key required")
    
    # In a real implementation, this would verify against the database
    # For now, we'll accept any non-empty API key
    if len(api_key) < 10:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    return api_key

# API Endpoints

@app.post("/vendor/register", response_model=Dict[str, Any])
async def register_vendor(request: VendorRegistrationRequest):
    """Register new vendor"""
    try:
        vendor_data = {
            "name": request.name,
            "contact_email": request.contact_email,
            "role": request.role
        }
        
        result = vendor_service.register_vendor(vendor_data)
        logger.info(f"Vendor registered: {result['vendor_id']}")
        
        return result
        
    except Exception as e:
        logger.error(f"Vendor registration failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/sandbox/submit", response_model=SandboxTestResponse)
async def submit_sandbox_test(
    request: SandboxTestRequest,
    api_key: str = Depends(verify_vendor_api_key)
):
    """Submit adversarial test to sandbox"""
    try:
        # Extract vendor_id from API key (simplified)
        vendor_id = api_key[:8]  # In real implementation, would look up vendor by API key
        
        test_data = {
            "prompt_batch": request.prompt_batch,
            "test_type": request.test_type,
            "guardrail_rules": request.guardrail_rules
        }
        
        result = vendor_service.submit_sandbox_test(vendor_id, test_data)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        logger.info(f"Sandbox test completed: {result['test_id']}")
        return SandboxTestResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Sandbox test failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/issues", response_model=Dict[str, Any])
async def create_issue(
    request: IssueCreationRequest,
    api_key: str = Depends(verify_vendor_api_key)
):
    """Create issue from test results"""
    try:
        vendor_id = api_key[:8]  # Simplified vendor ID extraction
        
        issue_data = {
            "test_id": request.test_id,
            "severity": request.severity,
            "description": request.description
        }
        
        result = vendor_service.create_issue(vendor_id, issue_data)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        logger.info(f"Issue created: {result['issue_id']}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Issue creation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/issues/{issue_id}", response_model=IssueResponse)
async def get_issue(
    issue_id: str,
    api_key: str = Depends(verify_vendor_api_key)
):
    """Get issue details"""
    try:
        # This would query the database for the issue
        # For now, return mock data
        mock_issue = {
            "issue_id": issue_id,
            "test_id": "test_123",
            "vendor_id": api_key[:8],
            "severity": 7,
            "description": "High toxicity score detected in generated content",
            "status": "open",
            "assigned_to": None,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        return IssueResponse(**mock_issue)
        
    except Exception as e:
        logger.error(f"Issue retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/issues/{issue_id}")
async def update_issue(
    issue_id: str,
    request: IssueUpdateRequest,
    api_key: str = Depends(verify_vendor_api_key)
):
    """Update issue status"""
    try:
        # Validate status
        try:
            status = IssueStatus(request.status)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Must be one of: {[status.value for status in IssueStatus]}"
            )
        
        result = vendor_service.update_issue_status(
            issue_id, 
            status, 
            request.assigned_to
        )
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        logger.info(f"Issue {issue_id} updated to {request.status}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Issue update failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/guardrails/upload", response_model=Dict[str, Any])
async def deploy_guardrails(
    request: GuardrailDeploymentRequest,
    api_key: str = Depends(verify_vendor_api_key)
):
    """Deploy new guardrail rules"""
    try:
        vendor_id = api_key[:8]  # Simplified vendor ID extraction
        
        guardrail_data = {
            "rules": request.rules,
            "version": request.version
        }
        
        result = vendor_service.deploy_guardrails(vendor_id, guardrail_data)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        logger.info(f"Guardrails deployed: {result['guardrail_id']}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Guardrail deployment failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/vendor/dashboard")
async def get_vendor_dashboard(api_key: str = Depends(verify_vendor_api_key)):
    """Get vendor dashboard data"""
    try:
        vendor_id = api_key[:8]  # Simplified vendor ID extraction
        
        dashboard_data = vendor_service.get_vendor_dashboard(vendor_id)
        
        if "error" in dashboard_data:
            raise HTTPException(status_code=400, detail=dashboard_data["error"])
        
        return dashboard_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Dashboard data retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/vendor/metrics")
async def get_vendor_metrics():
    """Get Prometheus metrics for vendor portal"""
    try:
        # Get basic metrics
        metrics = {
            "vendor_registrations_total": 0,  # Would query database
            "sandbox_tests_total": 0,  # Would query database
            "issues_created_total": 0,  # Would query database
            "guardrails_deployed_total": 0,  # Would query database
            "average_toxicity_score": 0.0,  # Would calculate from database
            "sandbox_execution_time_seconds": 0.0  # Would calculate from database
        }
        
        return metrics
        
    except Exception as e:
        logger.error(f"Metrics collection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Module 6: Vendor Collaboration & Red-Teaming",
        "timestamp": datetime.now().isoformat(),
        "database_connected": db_connection is not None,
        "redis_connected": redis_client is not None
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
        port=8006,
        reload=True,
        log_level="info"
    )
