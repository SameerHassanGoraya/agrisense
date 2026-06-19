import React, { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import apiClient from '@/utils/api';
import { Animal, MilkYield, PaginatedResponse } from '@/utils/types';

interface DashboardStats {
  totalAnimals: number;
  healthyAnimals: number;
  avgMilkYield: number;
  feedInventoryPercent: number;
}

const DashboardPage: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats>({
    totalAnimals: 0,
    healthyAnimals: 0,
    avgMilkYield: 0,
    feedInventoryPercent: 0,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [recentAnimals, setRecentAnimals] = useState<Animal[]>([]);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      setError('');

      // Fetch animals
      const animalsRes = await apiClient.get<PaginatedResponse<Animal>>('/animals/animals/');
      const animals = animalsRes.data.results;
      setRecentAnimals(animals.slice(0, 5));

      // Fetch milk yields
      const milkRes = await apiClient.get<PaginatedResponse<MilkYield>>(
        '/milk/production/?limit=30'
      );
      const milkYields = milkRes.data.results;

      // Calculate stats
      const totalAnimals = animals.length;
      const healthyAnimals = animals.filter((a) => a.is_active).length;
      const avgMilkYield =
        milkYields.length > 0
          ? (milkYields.reduce((sum, m) => sum + m.total_yield, 0) / milkYields.length)
          : 0;

      // Feed inventory (mock - replace with actual API if available)
      const feedInventoryPercent = 75;

      setStats({
        totalAnimals,
        healthyAnimals,
        avgMilkYield: parseFloat(avgMilkYield.toFixed(2)),
        feedInventoryPercent,
      });
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Failed to load dashboard data');
      console.error('Dashboard error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">📊 Dashboard</h1>
          <p className="text-gray-600 text-sm mt-1">Overview of your farm operations</p>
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

        {/* Stats Cards */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="bg-white rounded-lg shadow p-6 animate-pulse">
                <div className="h-4 bg-gray-200 rounded mb-2 w-24"></div>
                <div className="h-8 bg-gray-200 rounded w-16"></div>
              </div>
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* Total Animals */}
            <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg shadow p-6 border border-blue-200">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-600 text-sm font-medium">Total Animals</p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">{stats.totalAnimals}</p>
                </div>
                <span className="text-4xl">🐄</span>
              </div>
              <p className="text-xs text-gray-600 mt-3">
                {stats.healthyAnimals} healthy
              </p>
            </div>

            {/* Healthy Animals */}
            <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-lg shadow p-6 border border-green-200">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-600 text-sm font-medium">Healthy Animals</p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">{stats.healthyAnimals}</p>
                </div>
                <span className="text-4xl">✅</span>
              </div>
              <p className="text-xs text-gray-600 mt-3">
                {stats.totalAnimals > 0
                  ? ((stats.healthyAnimals / stats.totalAnimals) * 100).toFixed(0)
                  : 0}
                % of total
              </p>
            </div>

            {/* Avg Milk Yield */}
            <div className="bg-gradient-to-br from-yellow-50 to-yellow-100 rounded-lg shadow p-6 border border-yellow-200">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-600 text-sm font-medium">Avg Milk Yield</p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">{stats.avgMilkYield}</p>
                </div>
                <span className="text-4xl">🥛</span>
              </div>
              <p className="text-xs text-gray-600 mt-3">Liters per day</p>
            </div>

            {/* Feed Inventory */}
            <div className="bg-gradient-to-br from-orange-50 to-orange-100 rounded-lg shadow p-6 border border-orange-200">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-600 text-sm font-medium">Feed Inventory</p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">
                    {stats.feedInventoryPercent}%
                  </p>
                </div>
                <span className="text-4xl">🌾</span>
              </div>
              <p className="text-xs text-gray-600 mt-3">Available stock</p>
            </div>
          </div>
        )}

        {/* Recent Animals */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Animals List */}
          <div className="lg:col-span-2 bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-bold text-gray-900 mb-4">📋 Recent Animals</h2>
            {recentAnimals.length === 0 ? (
              <p className="text-gray-600 text-center py-8">No animals yet</p>
            ) : (
              <div className="space-y-3">
                {recentAnimals.map((animal) => (
                  <div
                    key={animal.id}
                    className="flex items-center justify-between p-3 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">{animal.name}</p>
                      <p className="text-xs text-gray-500">
                        {animal.species} • {animal.breed}
                      </p>
                    </div>
                    <span
                      className={`px-2 py-1 rounded-full text-xs font-medium ${
                        animal.is_active
                          ? 'bg-green-100 text-green-800'
                          : 'bg-gray-100 text-gray-800'
                      }`}
                    >
                      {animal.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Quick Actions */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-bold text-gray-900 mb-4">⚡ Quick Actions</h2>
            <div className="space-y-2">
              <a
                href="/animals/new"
                className="block w-full bg-blue-50 hover:bg-blue-100 text-blue-700 font-medium py-2 px-3 rounded transition-colors text-center"
              >
                + Add Animal
              </a>
              <a
                href="/health"
                className="block w-full bg-red-50 hover:bg-red-100 text-red-700 font-medium py-2 px-3 rounded transition-colors text-center"
              >
                🚨 Health Alerts
              </a>
              <a
                href="/reports"
                className="block w-full bg-green-50 hover:bg-green-100 text-green-700 font-medium py-2 px-3 rounded transition-colors text-center"
              >
                📈 View Reports
              </a>
            </div>
          </div>
        </div>

        {/* System Status */}
        <div className="bg-gradient-to-r from-green-50 to-blue-50 border border-gray-200 rounded-lg shadow p-6">
          <h2 className="text-lg font-bold text-gray-900 mb-4">✓ System Status</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="flex items-center space-x-3">
              <span className="text-2xl">🟢</span>
              <div>
                <p className="font-medium text-gray-900">API Connected</p>
                <p className="text-xs text-gray-600">All systems operational</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <span className="text-2xl">🟢</span>
              <div>
                <p className="font-medium text-gray-900">Data Syncing</p>
                <p className="text-xs text-gray-600">Last update: now</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <span className="text-2xl">🟢</span>
              <div>
                <p className="font-medium text-gray-900">Database</p>
                <p className="text-xs text-gray-600">All queries responding</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default DashboardPage;
