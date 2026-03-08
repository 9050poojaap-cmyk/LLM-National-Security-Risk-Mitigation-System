import React, { useState, useEffect } from 'react';
import {
  Container,
  Row,
  Col,
  Card,
  CardBody,
  CardHeader,
  CardTitle,
  Table,
  Badge,
  Progress,
  Alert,
  Button,
  Modal,
  ModalHeader,
  ModalBody,
  ModalFooter,
  Form,
  FormGroup,
  Label,
  Input,
  Select
} from 'reactstrap';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  HeatmapChart
} from 'recharts';

const RiskAssessmentDashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [modal, setModal] = useState(false);
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [newAlert, setNewAlert] = useState({
    detection_score: 0,
    propagation_metrics: { velocity: 0, amplification: 0 },
    sensitivity_factor: 1,
    recurrence_count: 0,
    geographic_spread: 0,
    temporal_intensity: 0
  });

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];

  useEffect(() => {
    fetchDashboardData();
    fetchAlerts();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await fetch('http://localhost:8000/risk/dashboard');
      if (response.ok) {
        const data = await response.json();
        setDashboardData(data);
      } else {
        setError('Failed to fetch dashboard data');
      }
    } catch (err) {
      setError('Error fetching dashboard data: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchAlerts = async () => {
    try {
      // Mock data for demonstration
      const mockAlerts = [
        {
          alert_id: 'alert_001',
          risk_score: 85.5,
          risk_level: 'CRITICAL',
          triage_status: 'investigating',
          threat_type: 'ai_generated_disinformation',
          created_at: new Date().toISOString(),
          forecast: {
            peak_propagation: 95.2,
            forecast_accuracy: 0.87
          }
        },
        {
          alert_id: 'alert_002',
          risk_score: 62.3,
          risk_level: 'HIGH',
          triage_status: 'new',
          threat_type: 'phishing_campaign',
          created_at: new Date(Date.now() - 3600000).toISOString(),
          forecast: {
            peak_propagation: 78.1,
            forecast_accuracy: 0.72
          }
        },
        {
          alert_id: 'alert_003',
          risk_score: 45.7,
          risk_level: 'MEDIUM',
          triage_status: 'new',
          threat_type: 'social_engineering',
          created_at: new Date(Date.now() - 7200000).toISOString(),
          forecast: {
            peak_propagation: 52.3,
            forecast_accuracy: 0.65
          }
        }
      ];
      setAlerts(mockAlerts);
    } catch (err) {
      setError('Error fetching alerts: ' + err.message);
    }
  };

  const handleSubmitAlert = async () => {
    try {
      const response = await fetch('http://localhost:8000/risk/ingest', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(newAlert),
      });

      if (response.ok) {
        const result = await response.json();
        setAlerts(prev => [...prev, {
          alert_id: result.alert_id,
          risk_score: result.risk_score,
          risk_level: result.risk_level,
          triage_status: result.triage_status,
          threat_type: 'new_threat',
          created_at: new Date().toISOString(),
          forecast: result.forecast
        }]);
        setModal(false);
        setNewAlert({
          detection_score: 0,
          propagation_metrics: { velocity: 0, amplification: 0 },
          sensitivity_factor: 1,
          recurrence_count: 0,
          geographic_spread: 0,
          temporal_intensity: 0
        });
      } else {
        setError('Failed to submit alert');
      }
    } catch (err) {
      setError('Error submitting alert: ' + err.message);
    }
  };

  const getRiskLevelColor = (level) => {
    switch (level) {
      case 'CRITICAL': return 'danger';
      case 'HIGH': return 'warning';
      case 'MEDIUM': return 'info';
      case 'LOW': return 'success';
      default: return 'secondary';
    }
  };

  const getTriageStatusColor = (status) => {
    switch (status) {
      case 'investigating': return 'warning';
      case 'mitigated': return 'success';
      case 'closed': return 'secondary';
      default: return 'primary';
    }
  };

  if (loading) {
    return (
      <Container className="mt-4">
        <div className="text-center">
          <div className="spinner-border" role="status">
            <span className="sr-only">Loading...</span>
          </div>
          <p>Loading Risk Assessment Dashboard...</p>
        </div>
      </Container>
    );
  }

  if (error) {
    return (
      <Container className="mt-4">
        <Alert color="danger">{error}</Alert>
      </Container>
    );
  }

  return (
    <Container fluid className="mt-4">
      <Row className="mb-4">
        <Col>
          <h2>🛡️ Risk Assessment Dashboard</h2>
          <p className="text-muted">Real-time threat risk analysis and forecasting</p>
        </Col>
        <Col className="text-right">
          <Button color="primary" onClick={() => setModal(true)}>
            + New Alert Assessment
          </Button>
        </Col>
      </Row>

      {/* Key Metrics */}
      <Row className="mb-4">
        <Col md={3}>
          <Card className="text-center">
            <CardBody>
              <h3 className="text-primary">{dashboardData?.total_alerts || 0}</h3>
              <p className="mb-0">Total Alerts</p>
            </CardBody>
          </Card>
        </Col>
        <Col md={3}>
          <Card className="text-center">
            <CardBody>
              <h3 className="text-danger">
                {dashboardData?.risk_distribution?.CRITICAL || 0}
              </h3>
              <p className="mb-0">Critical Risk</p>
            </CardBody>
          </Card>
        </Col>
        <Col md={3}>
          <Card className="text-center">
            <CardBody>
              <h3 className="text-warning">
                {dashboardData?.risk_distribution?.HIGH || 0}
              </h3>
              <p className="mb-0">High Risk</p>
            </CardBody>
          </Card>
        </Col>
        <Col md={3}>
          <Card className="text-center">
            <CardBody>
              <h3 className="text-info">
                {dashboardData?.risk_distribution?.MEDIUM || 0}
              </h3>
              <p className="mb-0">Medium Risk</p>
            </CardBody>
          </Card>
        </Col>
      </Row>

      {/* Charts Row */}
      <Row className="mb-4">
        <Col md={6}>
          <Card>
            <CardHeader>
              <CardTitle>Risk Level Distribution</CardTitle>
            </CardHeader>
            <CardBody>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={Object.entries(dashboardData?.risk_distribution || {}).map(([level, count]) => ({
                      name: level,
                      value: count
                    }))}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {Object.entries(dashboardData?.risk_distribution || {}).map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </CardBody>
          </Card>
        </Col>
        <Col md={6}>
          <Card>
            <CardHeader>
              <CardTitle>Top Active Campaigns</CardTitle>
            </CardHeader>
            <CardBody>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={dashboardData?.top_campaigns || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="campaign" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#8884d8" />
                </BarChart>
              </ResponsiveContainer>
            </CardBody>
          </Card>
        </Col>
      </Row>

      {/* Risk Timeline */}
      <Row className="mb-4">
        <Col>
          <Card>
            <CardHeader>
              <CardTitle>Risk Score Timeline</CardTitle>
            </CardHeader>
            <CardBody>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={dashboardData?.risk_timeline || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="avg_risk_score" stroke="#8884d8" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </CardBody>
          </Card>
        </Col>
      </Row>

      {/* Geographic Heatmap */}
      <Row className="mb-4">
        <Col>
          <Card>
            <CardHeader>
              <CardTitle>Geographic Risk Heatmap</CardTitle>
            </CardHeader>
            <CardBody>
              <Table responsive>
                <thead>
                  <tr>
                    <th>Region</th>
                    <th>Risk Level</th>
                    <th>Alert Count</th>
                    <th>Progress</th>
                  </tr>
                </thead>
                <tbody>
                  {(dashboardData?.geographic_heatmap || []).map((region, index) => (
                    <tr key={index}>
                      <td>{region.region}</td>
                      <td>
                        <Badge color={getRiskLevelColor(region.risk_level > 80 ? 'CRITICAL' : region.risk_level > 60 ? 'HIGH' : 'MEDIUM')}>
                          {region.risk_level.toFixed(1)}
                        </Badge>
                      </td>
                      <td>{region.alert_count}</td>
                      <td>
                        <Progress value={region.risk_level} color={getRiskLevelColor(region.risk_level > 80 ? 'CRITICAL' : region.risk_level > 60 ? 'HIGH' : 'MEDIUM')} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </Table>
            </CardBody>
          </Card>
        </Col>
      </Row>

      {/* Active Alerts Table */}
      <Row>
        <Col>
          <Card>
            <CardHeader>
              <CardTitle>Active Risk Assessments</CardTitle>
            </CardHeader>
            <CardBody>
              <Table responsive>
                <thead>
                  <tr>
                    <th>Alert ID</th>
                    <th>Risk Score</th>
                    <th>Risk Level</th>
                    <th>Triage Status</th>
                    <th>Threat Type</th>
                    <th>Peak Propagation</th>
                    <th>Created</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {alerts.map((alert) => (
                    <tr key={alert.alert_id}>
                      <td>{alert.alert_id}</td>
                      <td>
                        <Badge color={getRiskLevelColor(alert.risk_level)}>
                          {alert.risk_score.toFixed(1)}
                        </Badge>
                      </td>
                      <td>
                        <Badge color={getRiskLevelColor(alert.risk_level)}>
                          {alert.risk_level}
                        </Badge>
                      </td>
                      <td>
                        <Badge color={getTriageStatusColor(alert.triage_status)}>
                          {alert.triage_status}
                        </Badge>
                      </td>
                      <td>{alert.threat_type}</td>
                      <td>{alert.forecast?.peak_propagation?.toFixed(1) || 'N/A'}</td>
                      <td>{new Date(alert.created_at).toLocaleString()}</td>
                      <td>
                        <Button
                          size="sm"
                          color="info"
                          onClick={() => setSelectedAlert(alert)}
                        >
                          View Details
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </Table>
            </CardBody>
          </Card>
        </Col>
      </Row>

      {/* New Alert Modal */}
      <Modal isOpen={modal} toggle={() => setModal(false)}>
        <ModalHeader toggle={() => setModal(false)}>New Alert Assessment</ModalHeader>
        <ModalBody>
          <Form>
            <FormGroup>
              <Label>Detection Score (0-10)</Label>
              <Input
                type="number"
                min="0"
                max="10"
                step="0.1"
                value={newAlert.detection_score}
                onChange={(e) => setNewAlert({...newAlert, detection_score: parseFloat(e.target.value)})}
              />
            </FormGroup>
            <FormGroup>
              <Label>Propagation Velocity</Label>
              <Input
                type="number"
                min="0"
                value={newAlert.propagation_metrics.velocity}
                onChange={(e) => setNewAlert({
                  ...newAlert,
                  propagation_metrics: {...newAlert.propagation_metrics, velocity: parseFloat(e.target.value)}
                })}
              />
            </FormGroup>
            <FormGroup>
              <Label>Amplification Index</Label>
              <Input
                type="number"
                min="0"
                max="100"
                value={newAlert.propagation_metrics.amplification}
                onChange={(e) => setNewAlert({
                  ...newAlert,
                  propagation_metrics: {...newAlert.propagation_metrics, amplification: parseFloat(e.target.value)}
                })}
              />
            </FormGroup>
            <FormGroup>
              <Label>Sensitivity Factor (0-10)</Label>
              <Input
                type="number"
                min="0"
                max="10"
                step="0.1"
                value={newAlert.sensitivity_factor}
                onChange={(e) => setNewAlert({...newAlert, sensitivity_factor: parseFloat(e.target.value)})}
              />
            </FormGroup>
            <FormGroup>
              <Label>Recurrence Count</Label>
              <Input
                type="number"
                min="0"
                value={newAlert.recurrence_count}
                onChange={(e) => setNewAlert({...newAlert, recurrence_count: parseInt(e.target.value)})}
              />
            </FormGroup>
            <FormGroup>
              <Label>Geographic Spread (0-10)</Label>
              <Input
                type="number"
                min="0"
                max="10"
                step="0.1"
                value={newAlert.geographic_spread}
                onChange={(e) => setNewAlert({...newAlert, geographic_spread: parseFloat(e.target.value)})}
              />
            </FormGroup>
            <FormGroup>
              <Label>Temporal Intensity (0-24 hours)</Label>
              <Input
                type="number"
                min="0"
                max="24"
                step="0.1"
                value={newAlert.temporal_intensity}
                onChange={(e) => setNewAlert({...newAlert, temporal_intensity: parseFloat(e.target.value)})}
              />
            </FormGroup>
          </Form>
        </ModalBody>
        <ModalFooter>
          <Button color="primary" onClick={handleSubmitAlert}>
            Submit Assessment
          </Button>
          <Button color="secondary" onClick={() => setModal(false)}>
            Cancel
          </Button>
        </ModalFooter>
      </Modal>

      {/* Alert Details Modal */}
      <Modal isOpen={!!selectedAlert} toggle={() => setSelectedAlert(null)}>
        <ModalHeader toggle={() => setSelectedAlert(null)}>
          Alert Details: {selectedAlert?.alert_id}
        </ModalHeader>
        <ModalBody>
          {selectedAlert && (
            <div>
              <p><strong>Risk Score:</strong> {selectedAlert.risk_score}</p>
              <p><strong>Risk Level:</strong> {selectedAlert.risk_level}</p>
              <p><strong>Triage Status:</strong> {selectedAlert.triage_status}</p>
              <p><strong>Threat Type:</strong> {selectedAlert.threat_type}</p>
              <p><strong>Peak Propagation:</strong> {selectedAlert.forecast?.peak_propagation}</p>
              <p><strong>Forecast Accuracy:</strong> {(selectedAlert.forecast?.forecast_accuracy * 100).toFixed(1)}%</p>
              <p><strong>Created:</strong> {new Date(selectedAlert.created_at).toLocaleString()}</p>
            </div>
          )}
        </ModalBody>
        <ModalFooter>
          <Button color="secondary" onClick={() => setSelectedAlert(null)}>
            Close
          </Button>
        </ModalFooter>
      </Modal>
    </Container>
  );
};

export default RiskAssessmentDashboard;




