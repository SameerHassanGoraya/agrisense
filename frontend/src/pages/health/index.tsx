import React, { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import apiClient from '@/utils/api';
import { HealthAlert, Animal, PaginatedResponse } from '@/utils/types';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

const HealthPage: React.FC = () => {
  const [alerts, setAlerts] = useState<HealthAlert[]>([]);
  const [animals, setAnimals] = useState<Animal[]>([]);
  const [selectedAnimal, setSelectedAnimal] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [processingAlert, setProcessingAlert] = useState<string | null>(null);
  const [chartData, setChartData] = useState<any>(null);

  useEffect(() => {
    fetchData();
  }, []);

  useEffect(() => {
    if (selectedAnimal && alerts.length > 0) {
      generateChartData();
    }
  }, [selectedAnimal]);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError('');

      // Fetch animals
      const animalsRes = await apiClient.get<PaginatedResponse<Animal>>('/animals/animals/');
      setAnimals(animalsRes.data.results);
      if (animalsRes.data.results.length > 0) {
        setSelectedAnimal(animalsRes.data.results[0].id);
      }

      // Fetch alerts
      const alertsRes = await apiClient.get<{ results: HealthAlert[] }>(
        '/animals/alerts/?status=active'
      );
      setAlerts(alertsRes.data.results);
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Failed to load health data');
    } finally {
      setLoading(false);
    }
  };

  const generateChartData = async () => {
    try {
      // This is a mock chart generation - in production, you would fetch time series data
      const labels = ['12:00', '13:00', '14:00', '15:00', '16:00', '17:00'];
      const temperatures = [38.5, 38.3, 38.6, 38.2, 38.4, 38.5];
      const heartRates = [72, 75, 71, 73, 72, 74];

      setChartData({
        labels,
        datasets: [
          {
            label: 'Temperature (°C)',
            data: temperatures,
            borderColor: 'rgb(255, 99, 132)',
            backgroundColor: 'rgba(255, 99, 132, 0.1)',
            yAxisID: 'y',
            tension: 0.4,
          },
          {
            label: 'Heart Rate (bpm)',
            data: heartRates,
            borderColor: 'rgb(75, 192, 192)',
            backgroundColor: 'rgba(75, 192, 192, 0.1)',
            yAxisID: 'y1',
            tension: 0.4,
          },
        ],
      });
    } catch (err) {
      console.error('Error generating chart data:', err);
    }
  };

  const handleAlertAction = async (alertId: string, action: 'acknowledge' | 'resolve') => {
    try {
      setProcessingAlert(alertId);
      await apiClient.post(`/animals/alerts/${alertId}/${action}/`);

      setAlerts(alerts.filter((a) => a.id !== alertId));
    } catch (err: any) {
      setError(err?.response?.data?.message || `Failed to ${action} alert`);
    } finally {
      setProcessingAlert(null);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'low':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300';
      case 'medium':
        return 'bg-orange-100 text-orange-800 border-orange-300';
      case 'high':
        return 'bg-red-100 text-red-800 border-red-300';
      case 'critical':
        return 'bg-purple-100 text-purple-800 border-purple-300';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300';
    }
  };

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'critical':
        return '🔴';
      case 'high':
        return '🟠';
      case 'medium':
        return '🟡';
      case 'low':
        return '🟢';
      default:
        return '⚪';
    }
  };

  const criticalAlerts = alerts.filter((a) => a.severity === 'critical').length;
  const highAlerts = alerts.filter((a) => a.severity === 'high').length;

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">🏥 Health Monitoring</h1>
          <p className="text-gray-600 text-sm mt-1">Monitor animal health metrics and alerts</p>
        </div>

        {/* Alert Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="bg-red-50 border border-red-200 rounded-lg p-4">
            <p className="text-red-700 font-medium">Critical Alerts</p>
            <p className="text-3xl font-bold text-red-900">{criticalAlerts}</p>
          </div>
          <div className="bg-orange-50 border border-orange-200 rounded-lg p-4">
            <p className="text-orange-700 font-medium">High Priority Alerts</p>
            <p className="text-3xl font-bold text-orange-900">{highAlerts}</p>
          </div>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg flex items-start space-x-3">
            <span className="text-lg">⚠️</span>
            <div>
              <p className="font-medium">{error}</p>
              <button
                onClick={() => setError('')}
                className="text-xs mt-1 underline hover:no-underline"
              >
                Dismiss
              </button>
            </div>
          </div>
        )}

        {/* Metrics Chart */}
        {chartData && animals.length > 0 && (
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold text-gray-900">📊 Vital Signs Trend</h2>
              <select
                value={selectedAnimal}
                onChange={(e) => setSelectedAnimal(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none"
              >
                {animals.map((animal) => (
                  <option key={animal.id} value={animal.id}>
                    {animal.name}
                  </option>
                ))}
              </select>
            </div>
            <Line
              data={chartData}
              options={{
                responsive: true,
                interaction: {
                  mode: 'index' as const,
                  intersect: false,
                },
                plugins: {
                  legend: {
                    display: true,
                    position: 'top' as const,
                  },
                },
                scales: {
                  y: {
                    type: 'linear' as const,
                    display: true,
                    position: 'left' as const,
                    title: {
                      display: true,
                      text: 'Temperature (°C)',
                    },
                  },
                  y1: {
                    type: 'linear' as const,
                    display: true,
                    position: 'right' as const,
                    title: {
                      display: true,
                      text: 'Heart Rate (bpm)',
                    },
                    grid: {
                      drawOnChartArea: false,
                    },
                  },
                },
              }}
            />
          </div>
        )}

        {/* Active Alerts */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-bold text-gray-900 mb-4">🚨 Active Alerts</h2>
          {loading ? (
            <div className="text-center py-8">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto mb-4"></div>
              <p className="text-gray-600">Loading alerts...</p>
            </div>
          ) : alerts.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-gray-600 text-lg">✓ All systems healthy</p>
              <p className="text-gray-500 text-sm mt-1">No active alerts at this time</p>
            </div>
          ) : (
            <div className="space-y-3">
              {alerts.map((alert) => {
                const animal = animals.find((a) => a.id === alert.animal_id);
                return (
                  <div
                    key={alert.id}
                    className={`border-l-4 p-4 rounded flex items-start justify-between gap-4 ${getSeverityColor(
                      alert.severity
                    )}`}
                  >
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-1">
                        <span className="text-lg">{getSeverityIcon(alert.severity)}</span>
                        <p className="font-bold text-sm">{alert.alert_type}</p>
                      </div>
                      <p className="text-sm">{alert.message}</p>
                      <div className="text-xs opacity-75 mt-2 space-y-1">
                        <p>Animal: {animal?.name || 'Unknown'}</p>
                        <p>Time: {new Date(alert.created_at).toLocaleString()}</p>
                      </div>
                    </div>
                    <div className="flex flex-col space-y-2">
                      <button
                        onClick={() => handleAlertAction(alert.id, 'acknowledge')}
                        disabled={processingAlert === alert.id}
                        className="px-3 py-1 bg-blue-500 hover:bg-blue-600 disabled:bg-gray-400 text-white text-xs rounded transition-colors whitespace-nowrap"
                      >
                        {processingAlert === alert.id ? '...' : 'Acknowledge'}
                      </button>
                      <button
                        onClick={() => handleAlertAction(alert.id, 'resolve')}
                        disabled={processingAlert === alert.id}
                        className="px-3 py-1 bg-green-500 hover:bg-green-600 disabled:bg-gray-400 text-white text-xs rounded transition-colors whitespace-nowrap"
                      >
                        {processingAlert === alert.id ? '...' : 'Resolve'}
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Severity Legend */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-sm font-bold text-gray-900 mb-3">Alert Severity Levels</h3>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="flex items-center space-x-2 text-sm">
              <span className="text-lg">🔴</span>
              <span className="text-gray-700">Critical</span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <span className="text-lg">🟠</span>
              <span className="text-gray-700">High</span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <span className="text-lg">🟡</span>
              <span className="text-gray-700">Medium</span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <span className="text-lg">🟢</span>
              <span className="text-gray-700">Low</span>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default HealthPage;
