#!/usr/bin/env python3
"""
Module 5: Automated Risk & Threat Assessment
Real-time risk scoring and threat assessment with forecasting
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import psycopg2
from psycopg2.extras import RealDictCursor
import redis
import json
import uuid
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import requests
from statsmodels.tsa.arima.model import ARIMA
import warnings
warnings.filterwarnings("ignore")

class RiskLevel(Enum):
    MINIMAL = 1
    LOW = 2
    MEDIUM = 3
    HIGH = 4
    CRITICAL = 5

class TriageStatus(Enum):
    NEW = "new"
    INVESTIGATING = "investigating"
    MITIGATED = "mitigated"
    CLOSED = "closed"

@dataclass
class RiskMetrics:
    detection_score: float
    propagation_velocity: float
    amplification_index: float
    sensitivity_factor: float
    recurrence_count: int
    geographic_spread: float
    temporal_intensity: float

@dataclass
class RiskAssessment:
    alert_id: str
    risk_score: float
    risk_level: RiskLevel
    triage_status: TriageStatus
    metrics: RiskMetrics
    forecast_data: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

class RiskCalculator:
    """Calculate composite risk scores using multiple factors"""
    
    def __init__(self):
        self.weights = {
            'detection_score': 0.25,
            'propagation_velocity': 0.20,
            'amplification_index': 0.15,
            'sensitivity_factor': 0.15,
            'recurrence_count': 0.10,
            'geographic_spread': 0.10,
            'temporal_intensity': 0.05
        }
        
    def calculate_risk_score(self, metrics: RiskMetrics) -> Tuple[float, RiskLevel]:
        """Calculate composite risk score [0-100]"""
        
        # Normalize metrics to 0-1 scale
        normalized_metrics = {
            'detection_score': min(metrics.detection_score / 10, 1.0),
            'propagation_velocity': min(metrics.propagation_velocity / 1000, 1.0),
            'amplification_index': min(metrics.amplification_index / 100, 1.0),
            'sensitivity_factor': min(metrics.sensitivity_factor / 10, 1.0),
            'recurrence_count': min(metrics.recurrence_count / 10, 1.0),
            'geographic_spread': min(metrics.geographic_spread / 10, 1.0),
            'temporal_intensity': min(metrics.temporal_intensity / 24, 1.0)
        }
        
        # Calculate weighted score
        risk_score = sum(
            normalized_metrics[metric] * weight 
            for metric, weight in self.weights.items()
        ) * 100
        
        # Determine risk level
        if risk_score >= 80:
            risk_level = RiskLevel.CRITICAL
        elif risk_score >= 60:
            risk_level = RiskLevel.HIGH
        elif risk_score >= 40:
            risk_level = RiskLevel.MEDIUM
        elif risk_score >= 20:
            risk_level = RiskLevel.LOW
        else:
            risk_level = RiskLevel.MINIMAL
        
        return risk_score, risk_level

class ThreatForecaster:
    """Forecast threat propagation using ARIMA/LSTM models"""
    
    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        
    def forecast_propagation(self, alert_id: str, historical_data: List[Dict]) -> Dict[str, Any]:
        """Forecast threat propagation for next 24 hours"""
        
        if len(historical_data) < 10:
            # Not enough data for forecasting
            return self._generate_default_forecast()
        
        # Prepare time series data
        df = pd.DataFrame(historical_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.set_index('timestamp').sort_index()
        
        # Extract propagation metrics
        propagation_series = df['propagation_velocity'].resample('1H').mean().fillna(0)
        
        try:
            # Fit ARIMA model
            model = ARIMA(propagation_series, order=(1, 1, 1))
            fitted_model = model.fit()
            
            # Forecast next 24 hours
            forecast = fitted_model.forecast(steps=24)
            confidence_intervals = fitted_model.get_forecast(steps=24).conf_int()
            
            # Generate forecast data
            forecast_data = {
                'next_24h_propagation': forecast.tolist(),
                'confidence_intervals': {
                    'lower': confidence_intervals.iloc[:, 0].tolist(),
                    'upper': confidence_intervals.iloc[:, 1].tolist()
                },
                'peak_propagation': float(forecast.max()),
                'forecast_accuracy': self._calculate_accuracy(fitted_model),
                'model_type': 'ARIMA',
                'forecast_timestamp': datetime.now().isoformat()
            }
            
            return forecast_data
            
        except Exception as e:
            print(f"Forecasting error: {e}")
            return self._generate_default_forecast()
    
    def _generate_default_forecast(self) -> Dict[str, Any]:
        """Generate default forecast when insufficient data"""
        return {
            'next_24h_propagation': [0] * 24,
            'confidence_intervals': {
                'lower': [0] * 24,
                'upper': [0] * 24
            },
            'peak_propagation': 0.0,
            'forecast_accuracy': 0.0,
            'model_type': 'default',
            'forecast_timestamp': datetime.now().isoformat()
        }
    
    def _calculate_accuracy(self, model) -> float:
        """Calculate model accuracy"""
        try:
            # Use AIC as accuracy metric (lower is better)
            aic = model.aic
            # Convert to 0-1 scale (simplified)
            return max(0, min(1, 1 - (aic / 1000)))
        except:
            return 0.5

class RiskAssessmentService:
    """Main service for risk assessment and threat analysis"""
    
    def __init__(self, db_connection, redis_client):
        self.db = db_connection
        self.redis = redis_client
        self.risk_calculator = RiskCalculator()
        self.forecaster = ThreatForecaster()
        self.threshold_config = {
            'critical_threshold': 80,
            'high_threshold': 60,
            'medium_threshold': 40,
            'low_threshold': 20
        }
        
    def ingest_alert(self, alert_data: Dict[str, Any]) -> Dict[str, Any]:
        """Ingest new alert for risk assessment"""
        
        alert_id = str(uuid.uuid4())
        
        # Extract metrics from alert data
        metrics = RiskMetrics(
            detection_score=alert_data.get('detection_score', 0.0),
            propagation_velocity=alert_data.get('propagation_metrics', {}).get('velocity', 0.0),
            amplification_index=alert_data.get('propagation_metrics', {}).get('amplification', 0.0),
            sensitivity_factor=alert_data.get('sensitivity_factor', 1.0),
            recurrence_count=alert_data.get('recurrence_count', 0),
            geographic_spread=alert_data.get('geographic_spread', 0.0),
            temporal_intensity=alert_data.get('temporal_intensity', 0.0)
        )
        
        # Calculate risk score
        risk_score, risk_level = self.risk_calculator.calculate_risk_score(metrics)
        
        # Determine initial triage status
        triage_status = self._determine_triage_status(risk_level)
        
        # Get historical data for forecasting
        historical_data = self._get_historical_data(alert_data.get('threat_type', 'unknown'))
        
        # Generate forecast
        forecast_data = self.forecaster.forecast_propagation(alert_id, historical_data)
        
        # Create risk assessment
        assessment = RiskAssessment(
            alert_id=alert_id,
            risk_score=risk_score,
            risk_level=risk_level,
            triage_status=triage_status,
            metrics=metrics,
            forecast_data=forecast_data,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Store assessment
        self._store_assessment(assessment)
        
        # Check if threshold exceeded
        if risk_score >= self.threshold_config['critical_threshold']:
            self._trigger_webhook(assessment)
        
        # Update real-time dashboard
        self._update_dashboard_cache(assessment)
        
        return {
            'alert_id': alert_id,
            'risk_score': risk_score,
            'risk_level': risk_level.value,
            'triage_status': triage_status.value,
            'forecast': forecast_data,
            'status': 'assessed'
        }
    
    def get_alert_forecast(self, alert_id: str) -> Dict[str, Any]:
        """Get forecast for specific alert"""
        
        assessment = self._get_assessment_by_id(alert_id)
        if not assessment:
            return {'error': 'Assessment not found'}
        
        # Get updated historical data
        historical_data = self._get_historical_data_by_alert(alert_id)
        
        # Generate updated forecast
        forecast_data = self.forecaster.forecast_propagation(alert_id, historical_data)
        
        # Update assessment
        assessment.forecast_data = forecast_data
        assessment.updated_at = datetime.now()
        self._store_assessment(assessment)
        
        return {
            'alert_id': alert_id,
            'forecast': forecast_data,
            'last_updated': assessment.updated_at.isoformat()
        }
    
    def update_triage_status(self, alert_id: str, new_status: TriageStatus) -> Dict[str, Any]:
        """Update triage status of alert"""
        
        assessment = self._get_assessment_by_id(alert_id)
        if not assessment:
            return {'error': 'Assessment not found'}
        
        assessment.triage_status = new_status
        assessment.updated_at = datetime.now()
        
        self._store_assessment(assessment)
        
        return {
            'alert_id': alert_id,
            'triage_status': new_status.value,
            'updated_at': assessment.updated_at.isoformat()
        }
    
    def get_risk_dashboard_data(self) -> Dict[str, Any]:
        """Get data for risk assessment dashboard"""
        
        # Get recent assessments
        with self.db.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT * FROM risk_assessments 
                WHERE created_at >= %s
                ORDER BY created_at DESC
            """, (datetime.now() - timedelta(days=7),))
            assessments = cursor.fetchall()
        
        # Process data for dashboard
        dashboard_data = {
            'total_alerts': len(assessments),
            'risk_distribution': self._calculate_risk_distribution(assessments),
            'top_campaigns': self._get_top_campaigns(assessments),
            'risk_timeline': self._get_risk_timeline(assessments),
            'geographic_heatmap': self._get_geographic_heatmap(assessments),
            'propagation_graphs': self._get_propagation_graphs(assessments)
        }
        
        return dashboard_data
    
    def _determine_triage_status(self, risk_level: RiskLevel) -> TriageStatus:
        """Determine initial triage status based on risk level"""
        if risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            return TriageStatus.INVESTIGATING
        elif risk_level == RiskLevel.MEDIUM:
            return TriageStatus.NEW
        else:
            return TriageStatus.NEW
    
    def _get_historical_data(self, threat_type: str) -> List[Dict]:
        """Get historical data for forecasting"""
        with self.db.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT timestamp, propagation_velocity, amplification_index
                FROM risk_assessments ra
                JOIN risk_metrics rm ON ra.alert_id = rm.alert_id
                WHERE ra.threat_type = %s
                AND ra.created_at >= %s
                ORDER BY ra.created_at DESC
                LIMIT 100
            """, (threat_type, datetime.now() - timedelta(days=30)))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def _get_historical_data_by_alert(self, alert_id: str) -> List[Dict]:
        """Get historical data for specific alert"""
        with self.db.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT timestamp, propagation_velocity, amplification_index
                FROM risk_metrics
                WHERE alert_id = %s
                ORDER BY timestamp DESC
                LIMIT 50
            """, (alert_id,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def _store_assessment(self, assessment: RiskAssessment):
        """Store risk assessment in database"""
        with self.db.cursor() as cursor:
            # Store main assessment
            cursor.execute("""
                INSERT INTO risk_assessments 
                (alert_id, risk_score, risk_level, triage_status, forecast_data, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (alert_id) DO UPDATE SET
                risk_score = EXCLUDED.risk_score,
                risk_level = EXCLUDED.risk_level,
                triage_status = EXCLUDED.triage_status,
                forecast_data = EXCLUDED.forecast_data,
                updated_at = EXCLUDED.updated_at
            """, (
                assessment.alert_id, assessment.risk_score, assessment.risk_level.value,
                assessment.triage_status.value, json.dumps(assessment.forecast_data),
                assessment.created_at, assessment.updated_at
            ))
            
            # Store metrics
            cursor.execute("""
                INSERT INTO risk_metrics 
                (alert_id, detection_score, propagation_velocity, amplification_index, 
                 sensitivity_factor, recurrence_count, geographic_spread, temporal_intensity, timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                assessment.alert_id, assessment.metrics.detection_score,
                assessment.metrics.propagation_velocity, assessment.metrics.amplification_index,
                assessment.metrics.sensitivity_factor, assessment.metrics.recurrence_count,
                assessment.metrics.geographic_spread, assessment.metrics.temporal_intensity,
                assessment.created_at
            ))
            
            self.db.commit()
    
    def _get_assessment_by_id(self, alert_id: str) -> Optional[RiskAssessment]:
        """Get assessment by alert ID"""
        with self.db.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT ra.*, rm.* FROM risk_assessments ra
                LEFT JOIN risk_metrics rm ON ra.alert_id = rm.alert_id
                WHERE ra.alert_id = %s
                ORDER BY rm.timestamp DESC LIMIT 1
            """, (alert_id,))
            
            result = cursor.fetchone()
            if result:
                return RiskAssessment(
                    alert_id=result['alert_id'],
                    risk_score=result['risk_score'],
                    risk_level=RiskLevel(result['risk_level']),
                    triage_status=TriageStatus(result['triage_status']),
                    metrics=RiskMetrics(
                        detection_score=result['detection_score'],
                        propagation_velocity=result['propagation_velocity'],
                        amplification_index=result['amplification_index'],
                        sensitivity_factor=result['sensitivity_factor'],
                        recurrence_count=result['recurrence_count'],
                        geographic_spread=result['geographic_spread'],
                        temporal_intensity=result['temporal_intensity']
                    ),
                    forecast_data=json.loads(result['forecast_data']),
                    created_at=result['created_at'],
                    updated_at=result['updated_at']
                )
            return None
    
    def _trigger_webhook(self, assessment: RiskAssessment):
        """Trigger webhook for high-risk alerts"""
        webhook_data = {
            'alert_id': assessment.alert_id,
            'risk_score': assessment.risk_score,
            'risk_level': assessment.risk_level.value,
            'timestamp': assessment.created_at.isoformat(),
            'message': f'Critical risk alert: {assessment.alert_id}'
        }
        
        # Store in Redis for webhook processing
        self.redis.lpush('webhook_queue', json.dumps(webhook_data))
    
    def _update_dashboard_cache(self, assessment: RiskAssessment):
        """Update dashboard cache in Redis"""
        cache_key = f"dashboard:risk:{assessment.alert_id}"
        cache_data = {
            'risk_score': assessment.risk_score,
            'risk_level': assessment.risk_level.value,
            'triage_status': assessment.triage_status.value,
            'timestamp': assessment.created_at.isoformat()
        }
        
        self.redis.setex(cache_key, 3600, json.dumps(cache_data))  # 1 hour TTL
    
    def _calculate_risk_distribution(self, assessments: List[Dict]) -> Dict[str, int]:
        """Calculate risk level distribution"""
        distribution = {level.value: 0 for level in RiskLevel}
        
        for assessment in assessments:
            risk_level = assessment['risk_level']
            distribution[risk_level] += 1
        
        return distribution
    
    def _get_top_campaigns(self, assessments: List[Dict]) -> List[Dict]:
        """Get top active campaigns"""
        campaign_counts = {}
        
        for assessment in assessments:
            threat_type = assessment.get('threat_type', 'unknown')
            campaign_counts[threat_type] = campaign_counts.get(threat_type, 0) + 1
        
        # Sort by count and return top 5
        top_campaigns = sorted(
            campaign_counts.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:5]
        
        return [{'campaign': campaign, 'count': count} for campaign, count in top_campaigns]
    
    def _get_risk_timeline(self, assessments: List[Dict]) -> List[Dict]:
        """Get risk timeline data"""
        timeline_data = {}
        
        for assessment in assessments:
            date = assessment['created_at'].date()
            if date not in timeline_data:
                timeline_data[date] = {'date': date.isoformat(), 'risk_score': 0, 'count': 0}
            
            timeline_data[date]['risk_score'] += assessment['risk_score']
            timeline_data[date]['count'] += 1
        
        # Calculate average risk score per day
        for date_data in timeline_data.values():
            date_data['avg_risk_score'] = date_data['risk_score'] / date_data['count']
        
        return list(timeline_data.values())
    
    def _get_geographic_heatmap(self, assessments: List[Dict]) -> List[Dict]:
        """Get geographic heatmap data"""
        regions = ['North_America', 'Europe', 'Asia', 'South_America', 'Africa', 'Oceania']
        heatmap_data = []
        
        for region in regions:
            region_assessments = [a for a in assessments if a.get('region') == region]
            avg_risk = sum(a['risk_score'] for a in region_assessments) / len(region_assessments) if region_assessments else 0
            
            heatmap_data.append({
                'region': region,
                'risk_level': avg_risk,
                'alert_count': len(region_assessments)
            })
        
        return heatmap_data
    
    def _get_propagation_graphs(self, assessments: List[Dict]) -> List[Dict]:
        """Get propagation graph data"""
        graphs = []
        
        for assessment in assessments[:10]:  # Top 10 recent assessments
            forecast_data = json.loads(assessment.get('forecast_data', '{}'))
            
            graphs.append({
                'alert_id': assessment['alert_id'],
                'propagation_data': forecast_data.get('next_24h_propagation', []),
                'confidence_intervals': forecast_data.get('confidence_intervals', {}),
                'peak_propagation': forecast_data.get('peak_propagation', 0)
            })
        
        return graphs

# Database schema creation
def create_risk_assessment_schema(db_connection):
    """Create database schema for risk assessment"""
    with db_connection.cursor() as cursor:
        # Risk assessments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS risk_assessments (
                alert_id VARCHAR(36) PRIMARY KEY,
                risk_score DECIMAL(5,2) NOT NULL,
                risk_level VARCHAR(20) NOT NULL,
                triage_status VARCHAR(20) NOT NULL,
                forecast_data JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Risk metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS risk_metrics (
                id SERIAL PRIMARY KEY,
                alert_id VARCHAR(36) NOT NULL,
                detection_score DECIMAL(5,2),
                propagation_velocity DECIMAL(10,2),
                amplification_index DECIMAL(10,2),
                sensitivity_factor DECIMAL(5,2),
                recurrence_count INTEGER,
                geographic_spread DECIMAL(5,2),
                temporal_intensity DECIMAL(5,2),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (alert_id) REFERENCES risk_assessments(alert_id)
            )
        """)
        
        # Webhook logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS webhook_logs (
                id SERIAL PRIMARY KEY,
                alert_id VARCHAR(36) NOT NULL,
                webhook_url VARCHAR(255),
                payload JSONB,
                response_status INTEGER,
                response_body TEXT,
                triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
        def lpush(self, key, value):
            pass
        def setex(self, key, time, value):
            pass
    
    # Test risk assessment service
    db = MockDB()
    redis_client = MockRedis()
    
    risk_service = RiskAssessmentService(db, redis_client)
    
    # Test alert ingestion
    alert_data = {
        'detection_score': 8.5,
        'propagation_metrics': {
            'velocity': 500,
            'amplification': 75
        },
        'sensitivity_factor': 7.0,
        'recurrence_count': 3,
        'geographic_spread': 8.0,
        'temporal_intensity': 12.0,
        'threat_type': 'ai_generated_disinformation'
    }
    
    result = risk_service.ingest_alert(alert_data)
    print("Risk assessment:", result)
    
    print("✅ Module 5: Automated Risk & Threat Assessment - Implementation Complete!")

