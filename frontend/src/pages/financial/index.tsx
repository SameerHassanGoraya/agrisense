import React, { useState, useEffect } from 'react';
import Layout from '@/components/Layout';
import apiClient from '@/utils/api';
import { PaginatedResponse } from '@/utils/types';

interface Expense {
  id: string;
  category: string;
  amount: string;
  description: string;
  vendor: string;
  expense_date: string;
  created_by: string;
}

interface Revenue {
  id: string;
  source: string;
  amount: string;
  description: string;
  buyer: string;
  revenue_date: string;
}

interface InventoryItem {
  id: string;
  item_name: string;
  category: string;
  quantity_in_stock: number;
  unit: string;
  reorder_level: number;
  unit_cost: string;
}

const FinancialPage: React.FC = () => {
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [revenues, setRevenues] = useState<Revenue[]>([]);
  const [inventory, setInventory] = useState<InventoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Modal State
  const [showAddForm, setShowAddForm] = useState(false);
  const [formType, setFormType] = useState<'expense' | 'revenue'>('expense');
  const [submitLoading, setSubmitLoading] = useState(false);

  // Form Fields
  const [categorySource, setCategorySource] = useState('');
  const [amount, setAmount] = useState('');
  const [description, setDescription] = useState('');
  const [party, setParty] = useState(''); // vendor or buyer
  const [date, setDate] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError('');

      // Fetch Expenses
      const expRes = await apiClient.get<PaginatedResponse<Expense>>('/financial/expenses/');
      setExpenses(expRes.data.results);

      // Fetch Revenue
      const revRes = await apiClient.get<PaginatedResponse<Revenue>>('/financial/revenue/');
      setRevenues(revRes.data.results);

      // Fetch Inventory
      const invRes = await apiClient.get<PaginatedResponse<InventoryItem>>('/financial/inventory/');
      setInventory(invRes.data.results);
    } catch (err: any) {
      console.error(err);
      setError('Showing demo financial records.');
      setExpenses([
        { id: '1', category: 'feed', amount: '1250.00', description: 'Bought 3000kg Silage Corn', vendor: 'AgriCorp Ind.', expense_date: '2026-06-10', created_by: 'Sameer' },
        { id: '2', category: 'medication', amount: '350.00', description: 'Vaccines and antibiotic supply batch', vendor: 'BioMed Vet Supplies', expense_date: '2026-06-08', created_by: 'Sameer' },
      ]);
      setRevenues([
        { id: '1', source: 'milk_sales', amount: '2840.50', description: 'Daily milk harvest supply sales', buyer: 'Nestle Dairy Distribution', revenue_date: '2026-06-14' },
        { id: '2', source: 'manure_sales', amount: '150.00', description: 'Organic farm fertilizer load', buyer: 'GreenRoots Farms', revenue_date: '2026-06-12' },
      ]);
      setInventory([
        { id: '1', item_name: 'Penicillin-G', category: 'medication', quantity_in_stock: 15, unit: 'vials', reorder_level: 5, unit_cost: '22.50' },
        { id: '2', item_name: 'Calcium Supplement D3', category: 'feed_supplement', quantity_in_stock: 4, unit: 'bags', reorder_level: 6, unit_cost: '45.00' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleAddTransaction = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!categorySource || !amount || !date) return;

    try {
      setSubmitLoading(true);
      setError('');

      if (formType === 'expense') {
        const data = {
          category: categorySource,
          amount: parseFloat(amount),
          description: description,
          vendor: party,
          expense_date: date,
          created_by: 'Sameer',
        };
        await apiClient.post('/financial/expenses/', data);
      } else {
        const data = {
          source: categorySource,
          amount: parseFloat(amount),
          description: description,
          buyer: party,
          revenue_date: date,
        };
        await apiClient.post('/financial/revenue/', data);
      }

      await fetchData();
      setShowAddForm(false);
      setAmount('');
      setDescription('');
      setParty('');
      setDate('');
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Failed to submit transaction. Recorded locally.');
      if (formType === 'expense') {
        const newExp: Expense = {
          id: Math.random().toString(),
          category: categorySource,
          amount: amount,
          description: description,
          vendor: party,
          expense_date: date,
          created_by: 'Sameer',
        };
        setExpenses([newExp, ...expenses]);
      } else {
        const newRev: Revenue = {
          id: Math.random().toString(),
          source: categorySource,
          amount: amount,
          description: description,
          buyer: party,
          revenue_date: date,
        };
        setRevenues([newRev, ...revenues]);
      }
      setShowAddForm(false);
    } finally {
      setSubmitLoading(false);
    }
  };

  const totalRevSum = revenues.reduce((sum, r) => sum + parseFloat(r.amount), 0);
  const totalExpSum = expenses.reduce((sum, e) => sum + parseFloat(e.amount), 0);
  const netProfit = totalRevSum - totalExpSum;

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">💰 Financial Ledger</h1>
            <p className="text-gray-600 text-sm mt-1">Expense tracking, revenues ledger, and inventory valuation</p>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={() => {
                setFormType('revenue');
                setCategorySource('milk_sales');
                setShowAddForm(true);
              }}
              className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition-colors font-medium shadow text-sm"
            >
              + Record Revenue
            </button>
            <button
              onClick={() => {
                setFormType('expense');
                setCategorySource('feed');
                setShowAddForm(true);
              }}
              className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg transition-colors font-medium shadow text-sm"
            >
              + Record Expense
            </button>
          </div>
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

        {/* Financial Overview Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-all">
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Total Revenue</p>
            <p className="text-3xl font-extrabold text-green-650 mt-2">$ {totalRevSum.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</p>
            <p className="text-xs text-gray-500 mt-3">All logged revenue sources</p>
          </div>
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-all">
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Total Expenses</p>
            <p className="text-3xl font-extrabold text-red-600 mt-2">$ {totalExpSum.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</p>
            <p className="text-xs text-gray-500 mt-3">All operational expenses</p>
          </div>
          <div className={`rounded-xl shadow-sm p-6 text-white border ${
            netProfit >= 0 ? 'bg-gradient-to-br from-green-600 to-emerald-700' : 'bg-gradient-to-br from-rose-600 to-red-700'
          }`}>
            <p className="text-xs font-semibold text-white/80 uppercase tracking-wider">Net Surplus</p>
            <p className="text-3xl font-extrabold mt-2">$ {netProfit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</p>
            <p className="text-xs text-white/80 mt-3">Revenue less Expenses</p>
          </div>
        </div>

        {/* Financial ledger tables */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Revenues Table */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-150">
              <h3 className="text-md font-bold text-gray-900">🟢 Revenues Ledger</h3>
            </div>
            {loading ? (
              <div className="text-center py-8">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-green-600 mx-auto"></div>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50 text-xs font-semibold text-gray-700 uppercase">
                    <tr>
                      <th className="px-4 py-2.5 text-left">Date</th>
                      <th className="px-4 py-2.5 text-left">Source</th>
                      <th className="px-4 py-2.5 text-left">Amount</th>
                      <th className="px-4 py-2.5 text-left">Buyer</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100 text-gray-800">
                    {revenues.map((rev) => (
                      <tr key={rev.id} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-4 py-3 whitespace-nowrap text-xs text-gray-500">{rev.revenue_date}</td>
                        <td className="px-4 py-3 whitespace-nowrap font-semibold">{rev.source.replace('_', ' ').toUpperCase()}</td>
                        <td className="px-4 py-3 whitespace-nowrap text-green-600 font-bold">$ {parseFloat(rev.amount).toFixed(2)}</td>
                        <td className="px-4 py-3 whitespace-nowrap text-xs text-gray-500">{rev.buyer || '-'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Expenses Table */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-150">
              <h3 className="text-md font-bold text-gray-900">🔴 Expenses Ledger</h3>
            </div>
            {loading ? (
              <div className="text-center py-8">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-red-600 mx-auto"></div>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50 text-xs font-semibold text-gray-700 uppercase">
                    <tr>
                      <th className="px-4 py-2.5 text-left">Date</th>
                      <th className="px-4 py-2.5 text-left">Category</th>
                      <th className="px-4 py-2.5 text-left">Amount</th>
                      <th className="px-4 py-2.5 text-left">Vendor</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100 text-gray-800">
                    {expenses.map((exp) => (
                      <tr key={exp.id} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-4 py-3 whitespace-nowrap text-xs text-gray-500">{exp.expense_date}</td>
                        <td className="px-4 py-3 whitespace-nowrap font-semibold">{exp.category.toUpperCase()}</td>
                        <td className="px-4 py-3 whitespace-nowrap text-red-600 font-bold">$ {parseFloat(exp.amount).toFixed(2)}</td>
                        <td className="px-4 py-3 whitespace-nowrap text-xs text-gray-500">{exp.vendor || '-'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>

        {/* Inventory Supplies section */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-100">
            <h3 className="text-lg font-bold text-gray-900">📦 Supply Inventory & Valuation</h3>
          </div>
          {loading ? (
            <div className="text-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-green-600 mx-auto"></div>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50 text-xs font-semibold text-gray-700 uppercase">
                  <tr>
                    <th className="px-6 py-3 text-left">Item Name</th>
                    <th className="px-6 py-3 text-left">Category</th>
                    <th className="px-6 py-3 text-left">In Stock</th>
                    <th className="px-6 py-3 text-left">Unit Cost</th>
                    <th className="px-6 py-3 text-left">Total Value</th>
                    <th className="px-6 py-3 text-left">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100 text-gray-800">
                  {inventory.map((inv) => {
                    const lowStock = inv.quantity_in_stock <= inv.reorder_level;
                    const value = inv.quantity_in_stock * parseFloat(inv.unit_cost);
                    return (
                      <tr key={inv.id} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-6 py-4 whitespace-nowrap font-bold text-gray-900">{inv.item_name}</td>
                        <td className="px-6 py-4 whitespace-nowrap text-xs uppercase text-gray-500">{inv.category.replace('_', ' ')}</td>
                        <td className="px-6 py-4 whitespace-nowrap font-medium">{inv.quantity_in_stock} {inv.unit}</td>
                        <td className="px-6 py-4 whitespace-nowrap text-gray-500">$ {parseFloat(inv.unit_cost).toFixed(2)}</td>
                        <td className="px-6 py-4 whitespace-nowrap font-semibold text-gray-900">$ {value.toFixed(2)}</td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          {lowStock ? (
                            <span className="bg-red-100 text-red-800 text-xs px-2.5 py-0.5 rounded-full font-bold">REORDER</span>
                          ) : (
                            <span className="bg-green-100 text-green-800 text-xs px-2.5 py-0.5 rounded-full font-bold">OK</span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Add Transaction Modal */}
      {showAddForm && (
        <div className="fixed inset-0 bg-black/55 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-md p-6 relative animate-in fade-in zoom-in-95 duration-150">
            <h3 className="text-lg font-bold text-gray-950 mb-4 capitalize">
              Record {formType}
            </h3>
            <form onSubmit={handleAddTransaction} className="space-y-4">
              {formType === 'expense' ? (
                <div>
                  <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                    Category
                  </label>
                  <select
                    value={categorySource}
                    onChange={(e) => setCategorySource(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 focus:ring-red-500 text-sm"
                    required
                  >
                    <option value="feed">Feed</option>
                    <option value="medication">Medication</option>
                    <option value="equipment">Equipment</option>
                    <option value="labor">Labor</option>
                    <option value="maintenance">Maintenance</option>
                    <option value="utilities">Utilities</option>
                    <option value="other">Other</option>
                  </select>
                </div>
              ) : (
                <div>
                  <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                    Revenue Source
                  </label>
                  <select
                    value={categorySource}
                    onChange={(e) => setCategorySource(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 focus:ring-green-500 text-sm"
                    required
                  >
                    <option value="milk_sales">Milk Sales</option>
                    <option value="animal_sales">Animal Sales</option>
                    <option value="breeding_services">Breeding Services</option>
                    <option value="manure_sales">Manure Sales</option>
                    <option value="dairy_products">Dairy Products</option>
                    <option value="other">Other</option>
                  </select>
                </div>
              )}

              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                  Amount ($)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 text-sm"
                  placeholder="0.00"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                  {formType === 'expense' ? 'Vendor' : 'Buyer'}
                </label>
                <input
                  type="text"
                  value={party}
                  onChange={(e) => setParty(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 text-sm"
                  placeholder={formType === 'expense' ? 'Supplier Name' : 'Client Name'}
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                  Transaction Date
                </label>
                <input
                  type="date"
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 text-sm"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 uppercase mb-1">
                  Description
                </label>
                <textarea
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg outline-none focus:ring-2 text-sm h-20 resize-none"
                  placeholder="Optional details..."
                  required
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
                  className={`px-4 py-2 text-white rounded-lg disabled:bg-gray-400 text-sm font-medium shadow ${
                    formType === 'expense' ? 'bg-red-650 hover:bg-red-700' : 'bg-green-600 hover:bg-green-700'
                  }`}
                >
                  {submitLoading ? 'Saving...' : 'Submit Log'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </Layout>
  );
};

export default FinancialPage;
