import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import Layout from '@/components/Layout';
import apiClient from '@/utils/api';
import { Animal, PaginatedResponse } from '@/utils/types';

const AnimalsPage: React.FC = () => {
  const router = useRouter();
  const [animals, setAnimals] = useState<Animal[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [filterSpecies, setFilterSpecies] = useState('');
  const [deleting, setDeleting] = useState<string | null>(null);

  useEffect(() => {
    fetchAnimals();
  }, []);

  const fetchAnimals = async () => {
    try {
      setLoading(true);
      setError('');
      const response = await apiClient.get<PaginatedResponse<Animal>>('/animals/animals/');
      setAnimals(response.data.results);
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Failed to load animals');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (animalId: string) => {
    if (!confirm('Are you sure you want to delete this animal?')) return;

    try {
      setDeleting(animalId);
      await apiClient.delete(`/animals/animals/${animalId}/`);
      setAnimals(animals.filter((a) => a.id !== animalId));
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Failed to delete animal');
    } finally {
      setDeleting(null);
    }
  };

  const filteredAnimals = animals.filter((animal) => {
    const matchesSearch =
      animal.name.toLowerCase().includes(search.toLowerCase()) ||
      animal.animal_id.toLowerCase().includes(search.toLowerCase());
    const matchesSpecies = !filterSpecies || animal.species === filterSpecies;
    return matchesSearch && matchesSpecies;
  });

  const species = Array.from(new Set(animals.map((a) => a.species)));

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">🐄 Animals</h1>
            <p className="text-gray-600 text-sm mt-1">Manage your farm animals</p>
          </div>
          <Link
            href="/animals/new"
            className="inline-flex items-center space-x-2 bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition-colors font-medium"
          >
            <span>+</span>
            <span>New Animal</span>
          </Link>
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

        {/* Filters */}
        <div className="bg-white rounded-lg shadow p-4 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Search</label>
              <input
                type="text"
                placeholder="Search by name or ID..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Species</label>
              <select
                value={filterSpecies}
                onChange={(e) => setFilterSpecies(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none"
              >
                <option value="">All Species</option>
                {species.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Table */}
        <div className="bg-white rounded-lg shadow overflow-hidden">
          {loading ? (
            <div className="text-center py-12">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto mb-4"></div>
              <p className="text-gray-600">Loading animals...</p>
            </div>
          ) : filteredAnimals.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-600 text-lg">No animals found</p>
              <Link href="/animals/new" className="text-green-600 hover:text-green-700 text-sm mt-2 inline-block">
                Add your first animal →
              </Link>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 border-b border-gray-200">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      ID
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Name
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Species
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Breed
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Status
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {filteredAnimals.map((animal) => (
                    <tr key={animal.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        {animal.animal_id}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700">{animal.name}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700">{animal.species}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700">{animal.breed}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        <span
                          className={`px-3 py-1 rounded-full text-xs font-medium ${
                            animal.is_active
                              ? 'bg-green-100 text-green-800'
                              : 'bg-gray-100 text-gray-800'
                          }`}
                        >
                          {animal.is_active ? 'Active' : 'Inactive'}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm space-x-2 flex">
                        <button
                          onClick={() => router.push(`/animals/${animal.id}`)}
                          className="text-blue-600 hover:text-blue-900 font-medium"
                        >
                          View
                        </button>
                        <button
                          onClick={() => handleDelete(animal.id)}
                          disabled={deleting === animal.id}
                          className="text-red-600 hover:text-red-900 font-medium disabled:text-gray-400"
                        >
                          {deleting === animal.id ? 'Deleting...' : 'Delete'}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Stats */}
        {animals.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-gray-600 text-sm">Total Animals</p>
              <p className="text-3xl font-bold text-gray-900">{animals.length}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-gray-600 text-sm">Active</p>
              <p className="text-3xl font-bold text-green-600">{animals.filter((a) => a.is_active).length}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-gray-600 text-sm">Species</p>
              <p className="text-3xl font-bold text-blue-600">{species.length}</p>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
};

export default AnimalsPage;
