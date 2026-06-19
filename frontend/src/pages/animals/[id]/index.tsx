import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Link from 'next/link';
import Layout from '@/components/Layout';
import apiClient from '@/utils/api';
import { Animal, HealthAlert, HealthMetric } from '@/utils/types';

const AnimalDetailPage: React.FC = () => {
  const router = useRouter();
  const { id } = router.query;

  const [animal, setAnimal] = useState<Animal | null>(null);
  const [alerts, setAlerts] = useState<HealthAlert[]>([]);
  const [metrics, setMetrics] = useState<HealthMetric[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [processingAlert, setProcessingAlert] = useState<string | null>(null);

  useEffect(() => {
    if (id) {
      fetchAnimalDetail();
    }
  }, [id]);

  const fetchAnimalDetail = async () => {
    try {
      setLoading(true);
      setError('');

      // Fetch animal details
      const animalRes = await apiClient.get<Animal>(`/animals/animals/${id}/`);
      setAnimal(animalRes.data);

      // Fetch health alerts
      const alertsRes = await apiClient.get<{ results: HealthAlert[] }>(
        `/animals/alerts/?animal_id=${id}`
      );
      setAlerts(alertsRes.data.results);

      // Fetch health metrics
      const metricsRes = await apiClient.get<{ results: HealthMetric[] }>(
        `/animals/metrics/?animal_id=${id}`
      );
      setMetrics(metricsRes.data.results.slice(0, 10));
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Failed to load animal details');
    } finally {
      setLoading(false);
    }
  };

  const handleAlertAction = async (alertId: string, action: 'acknowledge' | 'resolve') => {
    try {
      setProcessingAlert(alertId);
      await apiClient.post(`/animals/alerts/${alertId}/${action}/`);
      
      setAlerts(
        alerts.map((a) =>
          a.id === alertId
            ? { ...a, status: action === 'acknowledge' ? 'acknowledged' : 'resolved' }
            : a
        )
      );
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

  const activeAlerts = alerts.filter((a) => a.status === 'active');

  if (loading) {
    return (
      <Layout>
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading animal details...</p>
        </div>
      </Layout>
    );
  }

  if (!animal) {
    return (
      <Layout>
        <div className="text-center py-12">
          <p className="text-gray-600 text-lg">Animal not found</p>
          <Link href="/animals" className="text-green-600 hover:text-green-700 mt-2 inline-block">
            Back to Animals →
          </Link>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <div className="flex items-center space-x-3">
              <Link href="/animals" className="text-blue-600 hover:text-blue-700">
                ← Animals
              </Link>
              <span className="text-gray-400">/</span>
              <h1 className="text-3xl font-bold text-gray-900">{animal.name}</h1>
            </div>
            <p className="text-gray-600 text-sm mt-1">ID: {animal.animal_id}</p>
          </div>
          <div>
            <span
              className={`px-4 py-2 rounded-full text-sm font-medium ${
                animal.is_active
                  ? 'bg-green-100 text-green-800'
                  : 'bg-gray-100 text-gray-800'
              }`}
            >
              {animal.is_active ? 'Active' : 'Inactive'}
            </span>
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

        {/* Animal Details */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Basic Information */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-bold text-gray-900 mb-4">📋 Basic Information</h2>
            <div className="space-y-3">
              <div>
                <p className="text-xs font-medium text-gray-500 uppercase">Species</p>
                <p className="text-gray-900 font-medium">{animal.species}</p>
              </div>
              <div>
                <p className="text-xs font-medium text-gray-500 uppercase">Breed</p>
                <p className="text-gray-900 font-medium">{animal.breed}</p>
              </div>
              <div>
                <p className="text-xs font-medium text-gray-500 uppercase">Date of Birth</p>
                <p className="text-gray-900 font-medium">
                  {new Date(animal.date_of_birth).toLocaleDateString()}
                </p>
              </div>
              <div>
                <p className="text-xs font-medium text-gray-500 uppercase">Weight</p>
                <p className="text-gray-900 font-medium">{animal.weight} kg</p>
              </div>
            </div>
          </div>

          {/* Latest Metrics */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-bold text-gray-900 mb-4">📊 Latest Metrics</h2>
            {metrics.length > 0 ? (
              <div className="space-y-3">
                <div>
                  <p className="text-xs font-medium text-gray-500 uppercase">Temperature</p>
                  <p className="text-gray-900 font-medium">{metrics[0].body_temperature}°C</p>
                </div>
                <div>
                  <p className="text-xs font-medium text-gray-500 uppercase">Heart Rate</p>
                  <p className="text-gray-900 font-medium">{metrics[0].heart_rate} bpm</p>
                </div>
                <div>
                  <p className="text-xs font-medium text-gray-500 uppercase">Respiratory Rate</p>
                  <p className="text-gray-900 font-medium">{metrics[0].respiration_rate} breaths/min</p>
                </div>
                <div>
                  <p className="text-xs font-medium text-gray-500 uppercase">Last Updated</p>
                  <p className="text-gray-900 font-medium">
                    {new Date(metrics[0].recorded_at).toLocaleString()}
                  </p>
                </div>
              </div>
            ) : (
              <p className="text-gray-600">No metrics available yet</p>
            )}
          </div>
        </div>

        {/* Health Alerts */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-bold text-gray-900 mb-4">🚨 Health Alerts</h2>
          {activeAlerts.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-gray-600">✓ No active alerts</p>
            </div>
          ) : (
            <div className="space-y-3">
              {activeAlerts.map((alert) => (
                <div
                  key={alert.id}
                  className={`border-l-4 p-4 rounded flex items-start justify-between ${getSeverityColor(
                    alert.severity
                  )}`}
                >
                  <div>
                    <p className="font-bold text-sm">{alert.alert_type}</p>
                    <p className="text-sm mt-1">{alert.message}</p>
                    <p className="text-xs mt-2 opacity-75">
                      {new Date(alert.created_at).toLocaleString()}
                    </p>
                  </div>
                  <div className="flex space-x-2 ml-4">
                    <button
                      onClick={() => handleAlertAction(alert.id, 'acknowledge')}
                      disabled={processingAlert === alert.id}
                      className="px-3 py-1 bg-blue-500 hover:bg-blue-600 disabled:bg-gray-400 text-white text-xs rounded transition-colors"
                    >
                      {processingAlert === alert.id ? '...' : 'Ack'}
                    </button>
                    <button
                      onClick={() => handleAlertAction(alert.id, 'resolve')}
                      disabled={processingAlert === alert.id}
                      className="px-3 py-1 bg-green-500 hover:bg-green-600 disabled:bg-gray-400 text-white text-xs rounded transition-colors"
                    >
                      {processingAlert === alert.id ? '...' : 'Resolve'}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Recent Metrics History */}
        {metrics.length > 0 && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-bold text-gray-900 mb-4">📈 Metrics History</h2>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 border-b border-gray-200">
                  <tr>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-700">
                      Timestamp
                    </th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-700">
                      Temp (°C)
                    </th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-700">
                      Heart Rate (bpm)
                    </th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-700">
                      Resp Rate
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {metrics.map((metric) => (
                    <tr key={metric.id} className="hover:bg-gray-50">
                      <td className="px-4 py-2 text-sm text-gray-900">
                        {new Date(metric.recorded_at).toLocaleString()}
                      </td>
                      <td className="px-4 py-2 text-sm text-gray-900">{metric.body_temperature}</td>
                      <td className="px-4 py-2 text-sm text-gray-900">{metric.heart_rate}</td>
                      <td className="px-4 py-2 text-sm text-gray-900">{metric.respiration_rate}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
};

export default AnimalDetailPage;
