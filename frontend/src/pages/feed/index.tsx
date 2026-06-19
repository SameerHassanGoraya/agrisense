import React, { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import apiClient from '@/utils/api';
import { Animal, PaginatedResponse } from '@/utils/types';

interface FeedType {
  id: string;
  name: string;
  unit: string;
  cost_per_unit: string;
}

interface FeedInventory {
  id: string;
  feed_type: FeedType;
  quantity_in_stock: number;
  reorder_level: number;
  reorder_quantity: number;
  supplier_name: string;
  last_restocked_date: string;
}

interface FeedingRecord {
  id: string;
  animal: string;
  animal_name?: string;
  animal_id?: string;
  feed_type: string;
  feed_type_name?: string;
  quantity_given: number;
  feeding_time: string;
  fed_by: string;
  notes: string;
}

interface FeedForecast {
  id: string;
  farm_wide: boolean;
  forecast_period_days: number;
  predicted_consumption: number;
  confidence_level: number;
  recommended_action: string;
  generated_at: string;
}

const FeedPage: React.FC = () => {
  const [inventories, setInventories] = useState<FeedInventory[]>([]);
  const [records, setRecords] = useState<FeedingRecord[]>([]);
  const [forecasts, setForecasts] = useState<FeedForecast[]>([]);
  const [animals, setAnimals] = useState<Animal[]>([]);
  const [feedTypes, setFeedTypes] = useState<FeedType[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showAddForm, setShowAddForm] = useState(false);
  const [submitLoading, setSubmitLoading] = useState(false);

  // Form state
  const [selectedAnimal, setSelectedAnimal] = useState('');
  const [selectedFeedType, setSelectedFeedType] = useState('');
  const [quantity, setQuantity] = useState('');
  const [fedBy, setFedBy] = useState('');
  const [notes, setNotes] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError('');

      // Fetch Feed Types
      const feedTypesRes = await apiClient.get<PaginatedResponse<FeedType>>('/feed/types/');
      setFeedTypes(feedTypesRes.data.results);

      // Fetch Inventory
      const inventoryRes = await apiClient.get<PaginatedResponse<FeedInventory>>('/feed/inventory/');
      setInventories(inventoryRes.data.results);

      // Fetch Feeding Records
      const recordsRes = await apiClient.get<PaginatedResponse<FeedingRecord>>('/feed/records/');
      setRecords(recordsRes.data.results);

      // Fetch Forecasts
      const forecastsRes = await apiClient.get<PaginatedResponse<FeedForecast>>('/feed/forecast/');
      setForecasts(forecastsRes.data.results);

      // Fetch Animals (for select dropdown)
      const animalsRes = await apiClient.get<PaginatedResponse<Animal>>('/animals/animals/');
      setAnimals(animalsRes.data.results);
      
      if (animalsRes.data.results.length > 0) {
        setSelectedAnimal(animalsRes.data.results[0].id);
      }
      if (feedTypesRes.data.results.length > 0) {
        setSelectedFeedType(feedTypesRes.data.results[0].id);
      }
    } catch (err: any) {
      console.error(err);
      setError('Failed to fetch feed data. Showing demo details.');
      // Populate demo data for visual completeness
      const demoFeedTypes: FeedType[] = [
        { id: '1', name: 'Alfalfa Hay', unit: 'kg', cost_per_unit: '0.45' },
        { id: '2', name: 'Silage Corn', unit: 'kg', cost_per_unit: '0.25' },
        { id: '3', name: 'Concentrate Mix A', unit: 'kg', cost_per_unit: '0.75' },
      ];
      setFeedTypes(demoFeedTypes);
      setInventories([
        { id: '1', feed_type: demoFeedTypes[0], quantity_in_stock: 1200, reorder_level: 500, reorder_quantity: 2000, supplier_name: 'GreenMeadows Supplies', last_restocked_date: '2026-06-10' },
        { id: '2', feed_type: demoFeedTypes[1], quantity_in_stock: 450, reorder_level: 600, reorder_quantity: 3000, supplier_name: 'AgriCorp Ind.', last_restocked_date: '2026-06-08' },
        { id: '3', feed_type: demoFeedTypes[2], quantity_in_stock: 800, reorder_level: 250, reorder_quantity: 1000, supplier_name: 'BioFeed Nutrition', last_restocked_date: '2026-06-12' },
      ]);
      setRecords([
        { id: '1', animal: '1', animal_name: 'Daisy', animal_id: 'COW-001', feed_type: '1', feed_type_name: 'Alfalfa Hay', quantity_given: 12.5, feeding_time: new Date().toISOString(), fed_by: 'Sameer', notes: 'Scheduled morning feed' },
        { id: '2', animal: '2', animal_name: 'Luna', animal_id: 'COW-002', feed_type: '3', feed_type_name: 'Concentrate Mix A', quantity_given: 5.0, feeding_time: new Date(Date.now() - 3600000).toISOString(), fed_by: 'Sameer', notes: 'High yield feed supplement' },
      ]);
      setForecasts([
        { id: '1', farm_wide: true, forecast_period_days: 7, predicted_consumption: 4200, confidence_level: 94.5, recommended_action: 'Silage stock is running low. Trigger order of 3000 kg to prevent feed deficit by end of week.', generated_at: new Date().toISOString() },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleAddFeedRecord = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedAnimal || !selectedFeedType || !quantity || !fedBy) return;

    try {
      setSubmitLoading(true);
      setError('');
      const data = {
        animal: parseInt(selectedAnimal),
        feed_type: parseInt(selectedFeedType),
        quantity_given: parseFloat(quantity),
        fed_by: fedBy,
        notes: notes,
      };

      const res = await apiClient.post<FeedingRecord>('/feed/records/', data);
      
      // Refresh feeding records
      await fetchData();
      setShowAddForm(false);
      setQuantity('');
      setNotes('');
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Failed to submit feeding record. Logged locally.');
      // Local fallback for client UX
      const newRecord: FeedingRecord = {
        id: Math.random().toString(),
        animal: selectedAnimal,
        animal_name: animals.find(a => a.id.toString() === selectedAnimal)?.name || 'Animal',
        feed_type: selectedFeedType,
        feed_type_name: feedTypes.find(f => f.id.toString() === selectedFeedType)?.name || 'Feed',
        quantity_given: parseFloat(quantity),
        feeding_time: new Date().toISOString(),
        fed_by: fedBy,
        notes: notes,
      };
      setRecords([newRecord, ...records]);
      setShowAddForm(false);
    } finally {
      setSubmitLoading(false);
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">🌾 Feed Optimization</h1>
            <p className="text-gray-600 text-sm mt-1">AI-driven ration tracking and stock prediction</p>
          </div>
          <button
            onClick={() => setShowAddForm(true)}
            className="inline-flex items-center space-x-2 bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition-colors font-medium shadow"
          >
            <span>+</span>
            <span>Record Feeding</span>
          </button>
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

        {/* Feed Inventory Stock Cards */}
        <div>
          <h2 className="text-lg font-bold text-gray-900 mb-3">📦 Stock Status</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {inventories.map((inv) => {
              const lowStock = inv.quantity_in_stock <= inv.reorder_level;
              return (
                <div
                  key={inv.id}
                  className={`bg-white rounded-xl shadow-sm border p-6 hover:shadow-md transition-all ${
                    lowStock ? 'border-red-300 bg-red-50/20' : 'border-gray-200'
                  }`}
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
                        {inv.feed_type?.name || 'Feed'}
                      </p>
                      <p className="text-3xl font-bold text-gray-950 mt-2">
                        {inv.quantity_in_stock.toLocaleString()} {inv.feed_type?.unit || 'kg'}
                      </p>
                    </div>
                    {lowStock && (
                      <span className="bg-red-100 text-red-800 text-xs px-2.5 py-1 rounded-full font-bold animate-pulse">
                        LOW STOCK
                      </span>
                    )}
                  </div>
                  <div className="mt-4 space-y-1.5 text-xs text-gray-600 border-t border-gray-100 pt-3">
                    <div className="flex justify-between">
                      <span>Reorder Level:</span>
                      <span className="font-semibold">{inv.reorder_level} {inv.feed_type?.unit}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Reorder Quantity:</span>
                      <span className="font-semibold">{inv.reorder_quantity} {inv.feed_type?.unit}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Supplier:</span>
                      <span className="font-semibold">{inv.supplier_name}</span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* AI Forecast & Recommendations */}
        {forecasts.length > 0 && (
          <div className="bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200 rounded-xl p-6 shadow-sm">
            <div className="flex items-center space-x-3 mb-3">
              <span className="text-2xl">🤖</span>
              <h3 className="font-bold text-green-950 text-lg">AI Feed Requirement Forecast</h3>
            </div>
            <p className="text-green-800 text-sm leading-relaxed mb-4">
              {forecasts[0].recommended_action}
            </p>
            <div className="flex space-x-6 text-xs text-green-700 font-medium bg-white/50 px-4 py-2 rounded-lg inline-flex">
              <div>
                Period: <span className="font-bold">{forecasts[0].forecast_period_days} Days</span>
              </div>
              <div>
                Predicted usage: <span className="font-bold">{forecasts[0].predicted_consumption} kg</span>
              </div>
              <div>
                Confidence level: <span className="font-bold">{forecasts[0].confidence_level}%</span>
              </div>
            </div>
          </div>
        )}

        {/* Feeding Logs */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-100">
            <h2 className="text-lg font-bold text-gray-900">📋 Recent Feeding Logs</h2>
          </div>
          {loading ? (
            <div className="text-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-green-600 mx-auto"></div>
            </div>
          ) : records.length === 0 ? (
            <p className="text-gray-500 text-center py-12">No feeding records found.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 text-xs font-semibold text-gray-700 uppercase">
                  <tr>
                    <th className="px-6 py-3 text-left">Time</th>
                    <th className="px-6 py-3 text-left">Animal</th>
                    <th className="px-6 py-3 text-left">Feed Type</th>
                    <th className="px-6 py-3 text-left">Quantity</th>
                    <th className="px-6 py-3 text-left">Fed By</th>
                    <th className="px-6 py-3 text-left">Notes</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100 text-sm text-gray-800">
                  {records.map((rec) => (
                    <tr key={rec.id} className="hover:bg-gray-50/50 transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap text-xs text-gray-500">
                        {new Date(rec.feeding_time).toLocaleString()}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap font-medium text-gray-900">
                        {rec.animal_name} ({rec.animal_id || rec.animal})
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {rec.feed_type_name || rec.feed_type}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {rec.quantity_given} kg
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-gray-500">
                        {rec.fed_by}
                      </td>
                      <td className="px-6 py-4 text-xs text-gray-500 max-w-xs truncate">
                        {rec.notes || '-'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Record Feeding Modal */}
      {showAddForm && (
        <div className="fixed inset-0 bg-black/55 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-md p-6 relative animate-in fade-in zoom-in-95 duration-150">
            <h3 className="text-lg font-bold text-gray-950 mb-4">Record Feeding Session</h3>
            <form onSubmit={handleAddFeedRecord} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                  Animal
                </label>
                <select
                  value={selectedAnimal}
                  onChange={(e) => setSelectedAnimal(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 focus:ring-green-500 text-sm"
                  required
                >
                  {animals.map((an) => (
                    <option key={an.id} value={an.id}>
                      {an.name} ({an.animal_id})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                  Feed Type
                </label>
                <select
                  value={selectedFeedType}
                  onChange={(e) => setSelectedFeedType(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 focus:ring-green-500 text-sm"
                  required
                >
                  {feedTypes.map((ft) => (
                    <option key={ft.id} value={ft.id}>
                      {ft.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                  Quantity (kg)
                </label>
                <input
                  type="number"
                  step="0.1"
                  value={quantity}
                  onChange={(e) => setQuantity(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 focus:ring-green-500 text-sm"
                  placeholder="e.g. 12.5"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                  Fed By
                </label>
                <input
                  type="text"
                  value={fedBy}
                  onChange={(e) => setFedBy(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 focus:ring-green-500 text-sm"
                  placeholder="Full Name"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                  Notes
                </label>
                <textarea
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 focus:ring-green-500 text-sm h-20 resize-none"
                  placeholder="Optional details..."
                />
              </div>

              <div className="flex justify-end space-x-3 pt-3">
                <button
                  type="button"
                  onClick={() => setShowAddForm(false)}
                  className="px-4 py-2 border border-gray-200 text-gray-600 rounded-lg hover:bg-gray-50 text-sm font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitLoading}
                  className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg disabled:bg-gray-400 text-sm font-medium shadow"
                >
                  {submitLoading ? 'Submitting...' : 'Save Log'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </Layout>
  );
};

export default FeedPage;
