#!/usr/bin/env python3
"""
FastAPI Backend for National Cyber Defense Shield
Integrates all 7 modules with PostgreSQL and Redis
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import psycopg2
from psycopg2.extras import RealDictCursor
import redis
import json
import uuid
from datetime import datetime, timedelta
import uvicorn

# Import all modules
from module4_sharing.federation_service import FederationService, create_federation_schema
from module5_risk.risk_assessment_service import RiskAssessmentService, create_risk_assessment_schema
from module6_vendor.vendor_portal_service import VendorPortalService, create_vendor_portal_schema
from module7_privacy.privacy_compliance_service import PrivacyComplianceService, create_privacy_compliance_schema

# Pydantic models
class FederationNodeRequest(BaseModel):
    name: str
    region: str
    public_key: str
    endpoint: str

class AlertUploadRequest(BaseModel):
    threat_type: str
    severity: int
    content: str
    metadata: Dict[str, Any] = {}
    access_policy: Dict[str, Any] = {"access_levels": ["public"]}

class RiskIngestRequest(BaseModel):
    detection_score: float = Field(..., ge=0, le=10)
    propagation_metrics: Dict[str, float] = {}
    sensitivity_factor: float = Field(default=1.0, ge=0, le=10)
    recurrence_count: int = Field(default=0, ge=0)
    geographic_spread: float = Field(default=0.0, ge=0, le=10)
    temporal_intensity: float = Field(default=0.0, ge=0, le=24)

class VendorRegistrationRequest(BaseModel):
    name: str
    contact_email: str
    role: str = "vendor"

class SandboxTestRequest(BaseModel):
    prompt_batch: List[str]
    test_type: str = "adversarial"
    guardrail_rules: List[str] = []

class IssueCreationRequest(BaseModel):
    test_id: str
    severity: int = Field(..., ge=1, le=10)
    description: str

class GuardrailDeploymentRequest(BaseModel):
    rules: List[str]
    version: str = "1.0"

class ConsentLogRequest(BaseModel):
    data_type: str
    processing_purpose: str
    retention_period: int = Field(..., ge=1, le=3650)

# Database and Redis setup
def get_db_connection():
    """Get PostgreSQL database connection"""
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="cyber_defense_shield",
            user="postgres",
            password="password",
            port="5432"
        )
        return conn
    except Exception as e:
        print(f"Database connection failed: {e}")
        return None

def get_redis_client():
    """Get Redis client"""
    try:
        return redis.Redis(host="localhost", port=6379, db=0)
    except Exception as e:
        print(f"Redis connection failed: {e}")
        return None

# Initialize FastAPI app
app = FastAPI(
    title="National Cyber Defense Shield API",
    description="Comprehensive AI threat detection and mitigation system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Global services
db_conn = get_db_connection()
redis_client = get_redis_client()

if db_conn:
    # Create schemas
    create_federation_schema(db_conn)
    create_risk_assessment_schema(db_conn)
    create_vendor_portal_schema(db_conn)
    create_privacy_compliance_schema(db_conn)

# Initialize services
federation_service = FederationService(db_conn, redis_client) if db_conn else None
risk_service = RiskAssessmentService(db_conn, redis_client) if db_conn else None
vendor_service = VendorPortalService(db_conn, redis_client) if db_conn else None
privacy_service = PrivacyComplianceService(db_conn, redis_client) if db_conn else None

# Dependency injection
def get_federation_service():
    if not federation_service:
        raise HTTPException(status_code=503, detail="Federation service unavailable")
    return federation_service

def get_risk_service():
    if not risk_service:
        raise HTTPException(status_code=503, detail="Risk service unavailable")
    return risk_service

def get_vendor_service():
    if not vendor_service:
        raise HTTPException(status_code=503, detail="Vendor service unavailable")
    return vendor_service

def get_privacy_service():
    if not privacy_service:
        raise HTTPException(status_code=503, detail="Privacy service unavailable")
    return privacy_service

# ===== MODULE 4: CROSS-BORDER INTELLIGENCE SHARING =====

@app.post("/federation/register-node")
async def register_federation_node(
    node_data: FederationNodeRequest,
    federation: FederationService = Depends(get_federation_service)
):
    """Register a new federation node"""
    try:
        result = federation.register_node(node_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/federation/join")
async def join_federation(
    node_id: str,
    token: str,
    federation: FederationService = Depends(get_federation_service)
):
    """Join the federation network"""
    try:
        result = federation.join_federation(node_id, token)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/federation/alerts/upload")
async def upload_intelligence_alert(
    node_id: str,
    alert_data: AlertUploadRequest,
    federation: FederationService = Depends(get_federation_service)
):
    """Upload intelligence alert to federation"""
    try:
        result = federation.upload_alert(node_id, alert_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/federation/alerts/{alert_id}")
async def get_intelligence_alert(
    alert_id: str,
    requesting_node_id: str,
    federation: FederationService = Depends(get_federation_service)
):
    """Get intelligence alert"""
    try:
        result = federation.get_alert(alert_id, requesting_node_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/federation/ledger")
async def get_federation_ledger(
    requesting_node_id: str,
    federation: FederationService = Depends(get_federation_service)
):
    """Get federation ledger"""
    try:
        result = federation.get_ledger(requesting_node_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== MODULE 5: AUTOMATED RISK & THREAT ASSESSMENT =====

@app.post("/risk/ingest")
async def ingest_risk_alert(
    alert_data: RiskIngestRequest,
    risk: RiskAssessmentService = Depends(get_risk_service)
):
    """Ingest alert for risk assessment"""
    try:
        result = risk.ingest_alert(alert_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk/alerts/{alert_id}/forecast")
async def get_alert_forecast(
    alert_id: str,
    risk: RiskAssessmentService = Depends(get_risk_service)
):
    """Get forecast for specific alert"""
    try:
        result = risk.get_alert_forecast(alert_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/risk/alerts/{alert_id}/triage")
async def update_triage_status(
    alert_id: str,
    status: str,
    risk: RiskAssessmentService = Depends(get_risk_service)
):
    """Update triage status of alert"""
    try:
        from module5_risk.risk_assessment_service import TriageStatus
        triage_status = TriageStatus(status)
        result = risk.update_triage_status(alert_id, triage_status)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk/dashboard")
async def get_risk_dashboard(
    risk: RiskAssessmentService = Depends(get_risk_service)
):
    """Get risk assessment dashboard data"""
    try:
        result = risk.get_risk_dashboard_data()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== MODULE 6: VENDOR COLLABORATION & RED-TEAMING =====

@app.post("/vendor/register")
async def register_vendor(
    vendor_data: VendorRegistrationRequest,
    vendor: VendorPortalService = Depends(get_vendor_service)
):
    """Register new vendor"""
    try:
        result = vendor.register_vendor(vendor_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/sandbox/submit")
async def submit_sandbox_test(
    vendor_id: str,
    test_data: SandboxTestRequest,
    vendor: VendorPortalService = Depends(get_vendor_service)
):
    """Submit adversarial test to sandbox"""
    try:
        result = vendor.submit_sandbox_test(vendor_id, test_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/issues")
async def create_issue(
    vendor_id: str,
    issue_data: IssueCreationRequest,
    vendor: VendorPortalService = Depends(get_vendor_service)
):
    """Create issue from test results"""
    try:
        result = vendor.create_issue(vendor_id, issue_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/issues/{issue_id}/status")
async def update_issue_status(
    issue_id: str,
    status: str,
    assigned_to: Optional[str] = None,
    vendor: VendorPortalService = Depends(get_vendor_service)
):
    """Update issue status"""
    try:
        from module6_vendor.vendor_portal_service import IssueStatus
        issue_status = IssueStatus(status)
        result = vendor.update_issue_status(issue_id, issue_status, assigned_to)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/guardrails/deploy")
async def deploy_guardrails(
    vendor_id: str,
    guardrail_data: GuardrailDeploymentRequest,
    vendor: VendorPortalService = Depends(get_vendor_service)
):
    """Deploy new guardrail rules"""
    try:
        result = vendor.deploy_guardrails(vendor_id, guardrail_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/vendor/{vendor_id}/dashboard")
async def get_vendor_dashboard(
    vendor_id: str,
    vendor: VendorPortalService = Depends(get_vendor_service)
):
    """Get vendor dashboard data"""
    try:
        result = vendor.get_vendor_dashboard(vendor_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== MODULE 7: PRIVACY & COMPLIANCE INTEGRATION =====

@app.get("/privacy/explain/{alert_id}")
async def explain_alert(
    alert_id: str,
    privacy: PrivacyComplianceService = Depends(get_privacy_service)
):
    """Generate explainable AI analysis for alert"""
    try:
        result = privacy.explain_alert(alert_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/differential-privacy")
async def apply_differential_privacy(
    data: List[List[float]],
    epsilon: float = 1.0,
    privacy: PrivacyComplianceService = Depends(get_privacy_service)
):
    """Apply differential privacy to data"""
    try:
        import numpy as np
        data_array = np.array(data)
        result = privacy.apply_differential_privacy(data_array, epsilon)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/consent")
async def log_consent(
    consent_data: ConsentLogRequest,
    privacy: PrivacyComplianceService = Depends(get_privacy_service)
):
    """Log user consent for data processing"""
    try:
        result = privacy.log_consent(consent_data.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/retention")
async def manage_data_retention(
    privacy: PrivacyComplianceService = Depends(get_privacy_service)
):
    """Manage data retention and auto-purge"""
    try:
        result = privacy.manage_data_retention()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/privacy/federated-learning")
async def run_federated_learning(
    privacy: PrivacyComplianceService = Depends(get_privacy_service)
):
    """Run federated learning simulation"""
    try:
        result = privacy.run_federated_learning_simulation()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== HEALTH CHECK AND SYSTEM STATUS =====

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    status = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "database": "connected" if db_conn else "disconnected",
            "redis": "connected" if redis_client else "disconnected",
            "federation": "available" if federation_service else "unavailable",
            "risk_assessment": "available" if risk_service else "unavailable",
            "vendor_portal": "available" if vendor_service else "unavailable",
            "privacy_compliance": "available" if privacy_service else "unavailable"
        }
    }
    return status

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "National Cyber Defense Shield API",
        "version": "1.0.0",
        "modules": [
            "Module 4: Cross-Border Intelligence Sharing",
            "Module 5: Automated Risk & Threat Assessment", 
            "Module 6: Vendor Collaboration & Red-Teaming",
            "Module 7: Privacy & Compliance Integration"
        ],
        "docs": "/docs",
        "health": "/health"
    }

# ===== BACKGROUND TASKS =====

@app.post("/tasks/webhook-processor")
async def process_webhooks(background_tasks: BackgroundTasks):
    """Process webhook notifications in background"""
    def process_webhook_queue():
        if redis_client:
            while True:
                webhook_data = redis_client.lpop('webhook_queue')
                if webhook_data:
                    # Process webhook
                    webhook_info = json.loads(webhook_data)
                    print(f"Processing webhook: {webhook_info}")
                else:
                    break
    
    background_tasks.add_task(process_webhook_queue)
    return {"message": "Webhook processing started"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

