import React, { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import apiClient from '@/utils/api';
import { PaginatedResponse } from '@/utils/types';

interface BarnEnvironment {
  id: string;
  barn_name: string;
  barn_section: string;
  capacity: number;
}

interface EnvironmentalMetric {
  id: string;
  barn: string;
  barn_name?: string;
  temperature: number;
  humidity: number;
  air_quality_co2: number;
  air_quality_ammonia: number;
  ventilation_rate: number;
  recorded_at: string;
}

interface EnvironmentalAlert {
  id: string;
  barn_name?: string;
  alert_type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  threshold_value: number;
  actual_value: number;
  status: string;
  triggered_at: string;
}

interface EnvironmentalOptimization {
  id: string;
  barn_name?: string;
  current_temperature: number;
  optimal_temperature_min: number;
  optimal_temperature_max: number;
  current_humidity: number;
  optimal_humidity_min: number;
  optimal_humidity_max: number;
  ventilation_recommendation: string;
  lighting_recommendation: string;
  estimated_impact_on_production: string;
}

const EnvironmentPage: React.FC = () => {
  const [barns, setBarns] = useState<BarnEnvironment[]>([]);
  const [metrics, setMetrics] = useState<EnvironmentalMetric[]>([]);
  const [alerts, setAlerts] = useState<EnvironmentalAlert[]>([]);
  const [optimizations, setOptimizations] = useState<EnvironmentalOptimization[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError('');

      // Fetch Barns
      const barnsRes = await apiClient.get<PaginatedResponse<BarnEnvironment>>('/environment/barns/');
      setBarns(barnsRes.data.results);

      // Fetch Metrics
      const metricsRes = await apiClient.get<PaginatedResponse<EnvironmentalMetric>>('/environment/metrics/');
      setMetrics(metricsRes.data.results);

      // Fetch Alerts
      const alertsRes = await apiClient.get<PaginatedResponse<EnvironmentalAlert>>('/environment/alerts/?status=active');
      setAlerts(alertsRes.data.results);

      // Fetch Optimizations
      const optRes = await apiClient.get<PaginatedResponse<EnvironmentalOptimization>>('/environment/optimization/');
      setOptimizations(optRes.data.results);
    } catch (err: any) {
      console.error(err);
      setError('Showing demo environmental logs.');
      // Local demo data
      setBarns([
        { id: '1', barn_name: 'Main Barn', barn_section: 'A', capacity: 100 },
        { id: '2', barn_name: 'Heifer Barn', barn_section: 'B', capacity: 60 },
      ]);
      setMetrics([
        { id: '1', barn: '1', barn_name: 'Main Barn', temperature: 21.5, humidity: 62.0, air_quality_co2: 650.0, air_quality_ammonia: 5.0, ventilation_rate: 8.5, recorded_at: new Date().toISOString() },
        { id: '2', barn: '2', barn_name: 'Heifer Barn', temperature: 24.2, humidity: 68.0, air_quality_co2: 820.0, air_quality_ammonia: 12.0, ventilation_rate: 6.0, recorded_at: new Date().toISOString() },
      ]);
      setAlerts([
        { id: '1', barn_name: 'Heifer Barn', alert_type: 'High Humidity', severity: 'medium', threshold_value: 65.0, actual_value: 68.0, status: 'active', triggered_at: new Date(Date.now() - 1800000).toISOString() },
      ]);
      setOptimizations([
        { id: '1', barn_name: 'Main Barn', current_temperature: 21.5, optimal_temperature_min: 15.0, optimal_temperature_max: 22.0, current_humidity: 62.0, optimal_humidity_min: 40.0, optimal_humidity_max: 60.0, ventilation_recommendation: 'Increase fan speed by 10% to reduce relative humidity.', lighting_recommendation: 'Maintain current lighting program.', estimated_impact_on_production: '+0.5L Milk yield per animal/day' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityBadge = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'bg-purple-100 text-purple-800 border-purple-250';
      case 'high':
        return 'bg-red-100 text-red-800 border-red-250';
      case 'medium':
        return 'bg-orange-100 text-orange-850 border-orange-250';
      default:
        return 'bg-yellow-105 text-yellow-850 border-yellow-250';
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">🌡️ Environment Monitoring</h1>
          <p className="text-gray-600 text-sm mt-1">Real-time barn conditions and automated climate logs</p>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg flex items-start space-x-3">
            <span className="text-lg">⚠️</span>
            <div>
              <p className="font-medium text-sm">{error}</p>
            </div>
          </div>
        )}

        {/* Barn Metrics Overview Cards */}
        <div>
          <h2 className="text-lg font-bold text-gray-950 mb-3">📍 Barn Status</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {metrics.map((m) => (
              <div key={m.id} className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-all">
                <div className="flex justify-between items-center mb-4">
                  <h3 className="font-extrabold text-gray-900 text-lg">{m.barn_name || 'Barn'}</h3>
                  <span className="text-xs text-gray-500">{new Date(m.recorded_at).toLocaleTimeString()}</span>
                </div>
                <div className="grid grid-cols-3 gap-4">
                  <div className="text-center p-3 bg-blue-50/50 rounded-lg">
                    <p className="text-xs text-gray-500 font-semibold uppercase">Temp</p>
                    <p className="text-xl font-bold text-blue-600 mt-1">{m.temperature} °C</p>
                  </div>
                  <div className="text-center p-3 bg-indigo-50/50 rounded-lg">
                    <p className="text-xs text-gray-500 font-semibold uppercase">Humidity</p>
                    <p className="text-xl font-bold text-indigo-600 mt-1">{m.humidity} %</p>
                  </div>
                  <div className="text-center p-3 bg-emerald-50/50 rounded-lg">
                    <p className="text-xs text-gray-500 font-semibold uppercase">CO₂ Level</p>
                    <p className="text-xl font-bold text-emerald-600 mt-1">{m.air_quality_co2} ppm</p>
                  </div>
                </div>
                <div className="mt-4 pt-3 border-t border-gray-100 flex justify-between text-xs text-gray-500">
                  <span>Ammonia: <strong className="text-gray-800">{m.air_quality_ammonia} ppm</strong></span>
                  <span>Ventilation: <strong className="text-gray-800">{m.ventilation_rate} ACH</strong></span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* AI Recommendations */}
        {optimizations.length > 0 && (
          <div className="bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-xl p-6 shadow-sm">
            <div className="flex items-center space-x-3 mb-3">
              <span className="text-2xl">🌬️</span>
              <h3 className="font-bold text-indigo-950 text-lg">AI Environmental Optimization Recommendations</h3>
            </div>
            {optimizations.map((opt) => (
              <div key={opt.id} className="space-y-4">
                <p className="text-indigo-900 text-sm leading-relaxed">
                  For <strong>{opt.barn_name || 'Main Barn'}</strong>: {opt.ventilation_recommendation} {opt.lighting_recommendation}
                </p>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs font-semibold">
                  <div className="bg-white/60 p-3 rounded-lg border border-blue-200">
                    Temp Target: <span className="text-indigo-700">{opt.optimal_temperature_min}°C - {opt.optimal_temperature_max}°C</span>
                  </div>
                  <div className="bg-white/60 p-3 rounded-lg border border-blue-200">
                    Humidity Target: <span className="text-indigo-700">{opt.optimal_humidity_min}% - {opt.optimal_humidity_max}%</span>
                  </div>
                  <div className="bg-white/60 p-3 rounded-lg border border-blue-200">
                    Est. Production Impact: <span className="text-emerald-700">{opt.estimated_impact_on_production}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Environmental Alerts */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-100">
            <h3 className="text-lg font-bold text-gray-900">🚨 Climate & Environment Alerts</h3>
          </div>
          {loading ? (
            <div className="text-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600 mx-auto"></div>
            </div>
          ) : alerts.length === 0 ? (
            <p className="text-center text-gray-500 py-12">✓ Climate conditions normal. No active alerts.</p>
          ) : (
            <div className="divide-y divide-gray-100">
              {alerts.map((al) => (
                <div key={al.id} className="p-4 hover:bg-gray-50/50 transition-colors flex items-center justify-between">
                  <div className="space-y-1">
                    <div className="flex items-center space-x-2">
                      <span className={`px-2 py-0.5 rounded-full text-xs font-bold border ${getSeverityBadge(al.severity)}`}>
                        {al.severity.toUpperCase()}
                      </span>
                      <span className="font-bold text-gray-900 text-sm">{al.alert_type}</span>
                    </div>
                    <p className="text-xs text-gray-650">
                      Barn: {al.barn_name} • Actual: <strong className="text-red-650">{al.actual_value}</strong> vs Threshold: <strong>{al.threshold_value}</strong>
                    </p>
                  </div>
                  <span className="text-xs text-gray-400">{new Date(al.triggered_at).toLocaleString()}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
};

export default EnvironmentPage;
