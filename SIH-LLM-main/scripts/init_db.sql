-- Database initialization script for LLM Security Risk Mitigation System
-- This script creates all necessary databases and schemas

-- Create databases for each module
CREATE DATABASE federation_db;
CREATE DATABASE risk_db;
CREATE DATABASE vendor_db;
CREATE DATABASE privacy_db;
CREATE DATABASE main_db;

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE federation_db TO llm_user;
GRANT ALL PRIVILEGES ON DATABASE risk_db TO llm_user;
GRANT ALL PRIVILEGES ON DATABASE vendor_db TO llm_user;
GRANT ALL PRIVILEGES ON DATABASE privacy_db TO llm_user;
GRANT ALL PRIVILEGES ON DATABASE main_db TO llm_user;

-- Connect to federation_db and create schema
\c federation_db;

-- Federation nodes table
CREATE TABLE IF NOT EXISTS federation_nodes (
    node_id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    region VARCHAR(100) NOT NULL,
    public_key TEXT NOT NULL,
    endpoint VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Intelligence alerts table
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
);

-- Federation ledger table
CREATE TABLE IF NOT EXISTS federation_ledger (
    block_id VARCHAR(36) PRIMARY KEY,
    prev_hash VARCHAR(64) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    alert_hash VARCHAR(64) NOT NULL,
    uploader_node_id VARCHAR(36) NOT NULL,
    signature VARCHAR(64) NOT NULL,
    FOREIGN KEY (uploader_node_id) REFERENCES federation_nodes(node_id)
);

-- Connect to risk_db and create schema
\c risk_db;

-- Risk assessments table
CREATE TABLE IF NOT EXISTS risk_assessments (
    alert_id VARCHAR(36) PRIMARY KEY,
    risk_score DECIMAL(5,2) NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    triage_status VARCHAR(20) NOT NULL,
    forecast_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Risk metrics table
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
);

-- Webhook logs table
CREATE TABLE IF NOT EXISTS webhook_logs (
    id SERIAL PRIMARY KEY,
    alert_id VARCHAR(36) NOT NULL,
    webhook_url VARCHAR(255),
    payload JSONB,
    response_status INTEGER,
    response_body TEXT,
    triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Connect to vendor_db and create schema
\c vendor_db;

-- Vendors table
CREATE TABLE IF NOT EXISTS vendors (
    vendor_id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255) NOT NULL,
    api_key VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Adversarial tests table
CREATE TABLE IF NOT EXISTS adversarial_tests (
    test_id VARCHAR(36) PRIMARY KEY,
    vendor_id VARCHAR(36) NOT NULL,
    prompt_batch JSONB NOT NULL,
    test_type VARCHAR(100) NOT NULL,
    guardrail_rules JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending',
    FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
);

-- Sandbox results table
CREATE TABLE IF NOT EXISTS sandbox_results (
    id SERIAL PRIMARY KEY,
    test_id VARCHAR(36) NOT NULL,
    generated_text TEXT,
    toxicity_score DECIMAL(5,2),
    watermark_detected BOOLEAN,
    guardrail_triggered BOOLEAN,
    execution_time DECIMAL(10,2),
    resource_usage JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (test_id) REFERENCES adversarial_tests(test_id)
);

-- Issues table
CREATE TABLE IF NOT EXISTS issues (
    issue_id VARCHAR(36) PRIMARY KEY,
    test_id VARCHAR(36) NOT NULL,
    vendor_id VARCHAR(36) NOT NULL,
    severity INTEGER NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(50) DEFAULT 'open',
    assigned_to VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (test_id) REFERENCES adversarial_tests(test_id),
    FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
);

-- Guardrail rules table
CREATE TABLE IF NOT EXISTS guardrail_rules (
    guardrail_id VARCHAR(36) PRIMARY KEY,
    vendor_id VARCHAR(36) NOT NULL,
    rules JSONB NOT NULL,
    version VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'deployed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
);

-- Connect to privacy_db and create schema
\c privacy_db;

-- Federated clients table
CREATE TABLE IF NOT EXISTS federated_clients (
    client_id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    region VARCHAR(100) NOT NULL,
    data_size INTEGER NOT NULL,
    privacy_level VARCHAR(50) NOT NULL,
    consent_status VARCHAR(50) NOT NULL,
    last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'active'
);

-- FL rounds table
CREATE TABLE IF NOT EXISTS fl_rounds (
    round_number INTEGER PRIMARY KEY,
    updates_count INTEGER NOT NULL,
    aggregated_weights JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Privacy audits table
CREATE TABLE IF NOT EXISTS privacy_audits (
    audit_id VARCHAR(36) PRIMARY KEY,
    data_type VARCHAR(100) NOT NULL,
    processing_purpose VARCHAR(255) NOT NULL,
    retention_period INTEGER NOT NULL,
    consent_token VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL
);

-- Model explanations table
CREATE TABLE IF NOT EXISTS model_explanations (
    explanation_id VARCHAR(36) PRIMARY KEY,
    alert_id VARCHAR(36) NOT NULL,
    explanation_method VARCHAR(50) NOT NULL,
    explanation_data JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Connect to main_db and create schema
\c main_db;

-- Analysis results table
CREATE TABLE IF NOT EXISTS analysis_results (
    id SERIAL PRIMARY KEY,
    text TEXT NOT NULL,
    detection_result JSONB,
    stylometric_analysis JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Network data table
CREATE TABLE IF NOT EXISTS network_data (
    id SERIAL PRIMARY KEY,
    node_id VARCHAR(100) NOT NULL,
    node_data JSONB NOT NULL,
    connections JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_federation_nodes_status ON federation_nodes(status);
CREATE INDEX IF NOT EXISTS idx_intelligence_alerts_node_id ON intelligence_alerts(node_id);
CREATE INDEX IF NOT EXISTS idx_intelligence_alerts_threat_type ON intelligence_alerts(threat_type);
CREATE INDEX IF NOT EXISTS idx_federation_ledger_timestamp ON federation_ledger(timestamp);

CREATE INDEX IF NOT EXISTS idx_risk_assessments_risk_level ON risk_assessments(risk_level);
CREATE INDEX IF NOT EXISTS idx_risk_assessments_triage_status ON risk_assessments(triage_status);
CREATE INDEX IF NOT EXISTS idx_risk_metrics_alert_id ON risk_metrics(alert_id);

CREATE INDEX IF NOT EXISTS idx_vendors_status ON vendors(status);
CREATE INDEX IF NOT EXISTS idx_adversarial_tests_vendor_id ON adversarial_tests(vendor_id);
CREATE INDEX IF NOT EXISTS idx_sandbox_results_test_id ON sandbox_results(test_id);
CREATE INDEX IF NOT EXISTS idx_issues_vendor_id ON issues(vendor_id);
CREATE INDEX IF NOT EXISTS idx_issues_status ON issues(status);

CREATE INDEX IF NOT EXISTS idx_federated_clients_status ON federated_clients(status);
CREATE INDEX IF NOT EXISTS idx_privacy_audits_data_type ON privacy_audits(data_type);
CREATE INDEX IF NOT EXISTS idx_model_explanations_alert_id ON model_explanations(alert_id);

-- Insert sample data for testing
\c federation_db;
INSERT INTO federation_nodes (node_id, name, region, public_key, endpoint) VALUES 
('demo-node-001', 'Demo Node', 'North America', 'demo_public_key', 'https://demo.example.com/api')
ON CONFLICT (node_id) DO NOTHING;

\c vendor_db;
INSERT INTO vendors (vendor_id, name, contact_email, api_key, role) VALUES 
('demo-vendor-001', 'Demo Vendor', 'demo@vendor.com', 'demo_api_key', 'vendor')
ON CONFLICT (vendor_id) DO NOTHING;

\c privacy_db;
INSERT INTO federated_clients (client_id, name, region, data_size, privacy_level, consent_status) VALUES 
('demo-client-001', 'Demo Client', 'North America', 1000, 'internal', 'granted')
ON CONFLICT (client_id) DO NOTHING;

-- Grant additional permissions
GRANT USAGE ON SCHEMA public TO llm_user;
GRANT CREATE ON SCHEMA public TO llm_user;

-- Create user for monitoring
CREATE USER monitoring_user WITH PASSWORD 'monitoring_password';
GRANT CONNECT ON DATABASE federation_db TO monitoring_user;
GRANT CONNECT ON DATABASE risk_db TO monitoring_user;
GRANT CONNECT ON DATABASE vendor_db TO monitoring_user;
GRANT CONNECT ON DATABASE privacy_db TO monitoring_user;
GRANT CONNECT ON DATABASE main_db TO monitoring_user;

-- Grant read-only access for monitoring
GRANT USAGE ON SCHEMA public TO monitoring_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO monitoring_user;

COMMIT;
