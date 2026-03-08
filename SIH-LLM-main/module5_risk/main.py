#!/usr/bin/env python3
"""
Module 5: Automated Risk & Threat Assessment - FastAPI Microservice
Real-time risk scoring and threat assessment with forecasting
"""

from fastapi import FastAPI, HTTPException, Depends, Query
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

# Import our risk assessment service
from risk_assessment_service import (
    RiskAssessmentService,
    RiskLevel,
    TriageStatus,
    RiskMetrics,
    create_risk_assessment_schema
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database and Redis connections
db_connection = None
redis_client = None
risk_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    global db_connection, redis_client, risk_service
    
    # Startup
    logger.info("Starting Module 5: Automated Risk & Threat Assessment")
    
    # Initialize database connection
    try:
        db_connection = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "risk_db"),
            user=os.getenv("DB_USER", "risk_user"),
            password=os.getenv("DB_PASSWORD", "risk_pass")
        )
        logger.info("Database connection established")
        
        # Create schema
        create_risk_assessment_schema(db_connection)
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
            db=os.getenv("REDIS_DB", "1"),
            decode_responses=True
        )
        redis_client.ping()
        logger.info("Redis connection established")
        
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        # Use mock for development
        redis_client = None
    
    # Initialize risk service
    if db_connection and redis_client:
        risk_service = RiskAssessmentService(db_connection, redis_client)
    else:
        # Use mock service for development
        from risk_assessment_service import MockDB, MockRedis
        risk_service = RiskAssessmentService(MockDB(), MockRedis())
    
    logger.info("Risk assessment service initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Module 5")
    if db_connection:
        db_connection.close()

# Create FastAPI app
app = FastAPI(
    title="Module 5: Automated Risk & Threat Assessment",
    description="Real-time risk scoring and threat assessment with forecasting",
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
class AlertIngestRequest(BaseModel):
    detection_score: float = Field(..., ge=0, le=10, description="AI detection confidence score")
    propagation_metrics: Dict[str, float] = Field(default_factory=dict, description="Propagation metrics")
    sensitivity_factor: float = Field(default=1.0, ge=0, le=10, description="Content sensitivity factor")
    recurrence_count: int = Field(default=0, ge=0, description="Number of similar incidents")
    geographic_spread: float = Field(default=0.0, ge=0, le=10, description="Geographic spread factor")
    temporal_intensity: float = Field(default=0.0, ge=0, le=24, description="Temporal intensity (hours)")
    threat_type: str = Field(default="unknown", description="Type of threat")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

class TriageUpdateRequest(BaseModel):
    triage_status: str = Field(..., description="New triage status")

class RiskAssessmentResponse(BaseModel):
    alert_id: str
    risk_score: float
    risk_level: str
    triage_status: str
    forecast: Dict[str, Any]
    status: str

class DashboardDataResponse(BaseModel):
    total_alerts: int
    risk_distribution: Dict[str, int]
    top_campaigns: List[Dict[str, Any]]
    risk_timeline: List[Dict[str, Any]]
    geographic_heatmap: List[Dict[str, Any]]
    propagation_graphs: List[Dict[str, Any]]

# API Endpoints

@app.post("/risk/ingest", response_model=RiskAssessmentResponse)
async def ingest_alert(request: AlertIngestRequest):
    """Ingest new alert for risk assessment"""
    try:
        alert_data = {
            "detection_score": request.detection_score,
            "propagation_metrics": request.propagation_metrics,
            "sensitivity_factor": request.sensitivity_factor,
            "recurrence_count": request.recurrence_count,
            "geographic_spread": request.geographic_spread,
            "temporal_intensity": request.temporal_intensity,
            "threat_type": request.threat_type,
            "metadata": request.metadata
        }
        
        result = risk_service.ingest_alert(alert_data)
        logger.info(f"Alert ingested: {result['alert_id']} with risk score {result['risk_score']}")
        
        return RiskAssessmentResponse(**result)
        
    except Exception as e:
        logger.error(f"Alert ingestion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk/alerts/highrisk")
async def get_high_risk_alerts(
    threshold: float = Query(default=60.0, ge=0, le=100, description="Risk threshold"),
    limit: int = Query(default=50, ge=1, le=1000, description="Maximum number of alerts")
):
    """Get high-risk alerts above threshold"""
    try:
        # This would query the database for high-risk alerts
        # For now, return mock data
        high_risk_alerts = [
            {
                "alert_id": "alert_001",
                "risk_score": 85.5,
                "risk_level": "CRITICAL",
                "triage_status": "investigating",
                "threat_type": "ai_generated_disinformation",
                "created_at": datetime.now().isoformat()
            },
            {
                "alert_id": "alert_002", 
                "risk_score": 72.3,
                "risk_level": "HIGH",
                "triage_status": "new",
                "threat_type": "coordinated_phishing",
                "created_at": datetime.now().isoformat()
            }
        ]
        
        # Filter by threshold
        filtered_alerts = [alert for alert in high_risk_alerts if alert["risk_score"] >= threshold]
        
        return {
            "alerts": filtered_alerts[:limit],
            "total_count": len(filtered_alerts),
            "threshold": threshold
        }
        
    except Exception as e:
        logger.error(f"High-risk alerts retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/risk/alerts/{alert_id}/triage")
async def update_triage_status(alert_id: str, request: TriageUpdateRequest):
    """Update triage status of alert"""
    try:
        # Validate triage status
        try:
            triage_status = TriageStatus(request.triage_status)
        except ValueError:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid triage status. Must be one of: {[status.value for status in TriageStatus]}"
            )
        
        result = risk_service.update_triage_status(alert_id, triage_status)
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        logger.info(f"Triage status updated for alert {alert_id}: {request.triage_status}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Triage status update failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk/alerts/{alert_id}/forecast")
async def get_alert_forecast(alert_id: str):
    """Get forecast for specific alert"""
    try:
        result = risk_service.get_alert_forecast(alert_id)
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        logger.info(f"Forecast retrieved for alert {alert_id}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Forecast retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk/export/topk")
async def export_top_risk_alerts(
    k: int = Query(default=50, ge=1, le=1000, description="Number of top alerts to export"),
    format: str = Query(default="json", description="Export format (json, csv)")
):
    """Export top K risk alerts"""
    try:
        # This would query the database for top K alerts
        # For now, return mock data
        top_alerts = [
            {
                "alert_id": f"alert_{i:03d}",
                "risk_score": 90.0 - (i * 2),
                "risk_level": "CRITICAL" if i < 5 else "HIGH",
                "threat_type": f"threat_type_{i % 3}",
                "created_at": datetime.now().isoformat()
            }
            for i in range(min(k, 20))
        ]
        
        if format.lower() == "csv":
            # Convert to CSV format
            import csv
            import io
            
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=top_alerts[0].keys())
            writer.writeheader()
            writer.writerows(top_alerts)
            
            return {
                "format": "csv",
                "data": output.getvalue(),
                "count": len(top_alerts)
            }
        else:
            return {
                "format": "json",
                "alerts": top_alerts,
                "count": len(top_alerts)
            }
        
    except Exception as e:
        logger.error(f"Top K alerts export failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk/dashboard", response_model=DashboardDataResponse)
async def get_dashboard_data():
    """Get data for risk assessment dashboard"""
    try:
        dashboard_data = risk_service.get_risk_dashboard_data()
        logger.info("Dashboard data retrieved")
        
        return DashboardDataResponse(**dashboard_data)
        
    except Exception as e:
        logger.error(f"Dashboard data retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risk/metrics")
async def get_risk_metrics():
    """Get Prometheus metrics for risk assessment"""
    try:
        # Get basic metrics
        metrics = {
            "risk_assessments_total": 0,  # Would query database
            "high_risk_alerts_total": 0,  # Would query database
            "critical_risk_alerts_total": 0,  # Would query database
            "average_risk_score": 0.0,  # Would calculate from database
            "forecast_accuracy": 0.85,  # Would calculate from historical data
            "triage_response_time_seconds": 0.0  # Would calculate from timestamps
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
        "service": "Module 5: Automated Risk & Threat Assessment",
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
        port=8005,
        reload=True,
        log_level="info"
    )
