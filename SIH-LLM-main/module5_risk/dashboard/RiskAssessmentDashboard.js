import React, { useState, useEffect } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  HeatmapGrid
} from 'recharts';

const RiskAssessmentDashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await fetch('http://localhost:8005/risk/dashboard');
      if (!response.ok) {
        throw new Error('Failed to fetch dashboard data');
      }
      const data = await response.json();
      setDashboardData(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-xl">Loading Risk Assessment Dashboard...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-red-500 text-xl">Error: {error}</div>
      </div>
    );
  }

  if (!dashboardData) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-xl">No data available</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">
          Risk Assessment Dashboard
        </h1>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-700">Total Alerts</h3>
            <p className="text-3xl font-bold text-blue-600">{dashboardData.total_alerts}</p>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-700">High Risk</h3>
            <p className="text-3xl font-bold text-orange-600">
              {dashboardData.risk_distribution.HIGH || 0}
            </p>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-700">Critical Risk</h3>
            <p className="text-3xl font-bold text-red-600">
              {dashboardData.risk_distribution.CRITICAL || 0}
            </p>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-700">Active Campaigns</h3>
            <p className="text-3xl font-bold text-green-600">
              {dashboardData.top_campaigns.length}
            </p>
          </div>
        </div>

        {/* Risk Distribution Pie Chart */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-xl font-semibold text-gray-700 mb-4">Risk Level Distribution</h3>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={Object.entries(dashboardData.risk_distribution).map(([level, count]) => ({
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
                  {Object.entries(dashboardData.risk_distribution).map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>

          {/* Top Campaigns Bar Chart */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-xl font-semibold text-gray-700 mb-4">Top Active Campaigns</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={dashboardData.top_campaigns}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="campaign" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#8884d8" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Risk Timeline */}
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <h3 className="text-xl font-semibold text-gray-700 mb-4">Risk Timeline (7 Days)</h3>
          <ResponsiveContainer width="100%" height={400}>
            <LineChart data={dashboardData.risk_timeline}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line 
                type="monotone" 
                dataKey="avg_risk_score" 
                stroke="#8884d8" 
                strokeWidth={2}
                name="Average Risk Score"
              />
              <Line 
                type="monotone" 
                dataKey="count" 
                stroke="#82ca9d" 
                strokeWidth={2}
                name="Alert Count"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Geographic Heatmap */}
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <h3 className="text-xl font-semibold text-gray-700 mb-4">Geographic Risk Heatmap</h3>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            {dashboardData.geographic_heatmap.map((region, index) => (
              <div key={index} className="text-center">
                <div 
                  className="h-20 rounded-lg flex items-center justify-center text-white font-semibold"
                  style={{
                    backgroundColor: `rgba(255, 0, 0, ${region.risk_level / 100})`
                  }}
                >
                  {region.region}
                </div>
                <p className="text-sm text-gray-600 mt-2">
                  {region.alert_count} alerts
                </p>
                <p className="text-sm text-gray-500">
                  Risk: {region.risk_level.toFixed(1)}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Propagation Graphs */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-xl font-semibold text-gray-700 mb-4">Threat Propagation Forecasts</h3>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {dashboardData.propagation_graphs.slice(0, 4).map((graph, index) => (
              <div key={index} className="border rounded-lg p-4">
                <h4 className="font-semibold text-gray-700 mb-2">
                  Alert {graph.alert_id}
                </h4>
                <ResponsiveContainer width="100%" height={200}>
                  <LineChart data={graph.propagation_data.map((value, i) => ({
                    hour: i,
                    propagation: value
                  }))}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="hour" />
                    <YAxis />
                    <Tooltip />
                    <Line 
                      type="monotone" 
                      dataKey="propagation" 
                      stroke="#8884d8" 
                      strokeWidth={2}
                    />
                  </LineChart>
                </ResponsiveContainer>
                <p className="text-sm text-gray-600 mt-2">
                  Peak: {graph.peak_propagation.toFixed(2)}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default RiskAssessmentDashboard;
