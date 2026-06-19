import React from 'react';

interface DashboardProps {
  title: string;
  description?: string;
}

export default function Dashboard({ title, description }: DashboardProps) {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900">{title}</h1>
          {description && <p className="text-lg text-gray-600 mt-2">{description}</p>}
        </div>

        {/* Dashboard Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {/* Stats Cards */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-gray-500 text-sm font-semibold">Active Animals</h3>
            <p className="text-3xl font-bold text-gray-900 mt-2">142</p>
            <p className="text-green-600 text-sm mt-2">+2.5% from last week</p>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-gray-500 text-sm font-semibold">Avg Milk Yield</h3>
            <p className="text-3xl font-bold text-gray-900 mt-2">18.5L</p>
            <p className="text-green-600 text-sm mt-2">+1.2% from last week</p>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-gray-500 text-sm font-semibold">Healthy Animals</h3>
            <p className="text-3xl font-bold text-gray-900 mt-2">138</p>
            <p className="text-red-600 text-sm mt-2">4 animals need attention</p>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-gray-500 text-sm font-semibold">Feed Inventory</h3>
            <p className="text-3xl font-bold text-gray-900 mt-2">85%</p>
            <p className="text-yellow-600 text-sm mt-2">Reorder in 5 days</p>
          </div>
        </div>

        {/* Welcome Message */}
        <div className="bg-white rounded-lg shadow-md p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Welcome to AgriSense</h2>
          <p className="text-gray-700 leading-relaxed">
            AgriSense is your AI-powered dairy farm management platform. Monitor animal health, optimize feed consumption,
            track milk production, and make data-driven decisions to maximize your farm's efficiency and profitability.
          </p>
          <div className="mt-6 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="p-4 border border-gray-200 rounded-lg">
              <h3 className="font-semibold text-gray-900">📊 Analytics</h3>
              <p className="text-sm text-gray-600 mt-2">Real-time farm performance metrics</p>
            </div>
            <div className="p-4 border border-gray-200 rounded-lg">
              <h3 className="font-semibold text-gray-900">🏥 Health Monitoring</h3>
              <p className="text-sm text-gray-600 mt-2">Individual animal health tracking</p>
            </div>
            <div className="p-4 border border-gray-200 rounded-lg">
              <h3 className="font-semibold text-gray-900">🤖 AI Predictions</h3>
              <p className="text-sm text-gray-600 mt-2">Predictive disease and production forecasts</p>
            </div>
            <div className="p-4 border border-gray-200 rounded-lg">
              <h3 className="font-semibold text-gray-900">💰 Financial</h3>
              <p className="text-sm text-gray-600 mt-2">Expense and revenue management</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
