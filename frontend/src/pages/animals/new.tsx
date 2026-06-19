import React, { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import Layout from '@/components/Layout';
import apiClient from '@/utils/api';
import { AnimalCreateRequest, Animal } from '@/utils/types';

const NewAnimalPage: React.FC = () => {
  const router = useRouter();
  const [formData, setFormData] = useState<Partial<AnimalCreateRequest>>({
    animal_id: '',
    name: '',
    species: 'Cattle',
    breed: '',
    date_of_birth: '',
    weight: 0,
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'weight' ? parseFloat(value) : value,
    }));
  };

  const validateForm = (): string | null => {
    if (!formData.animal_id || !formData.name || !formData.breed || !formData.date_of_birth) {
      return 'All fields are required.';
    }
    if (formData.weight! <= 0) {
      return 'Weight must be greater than 0.';
    }
    return null;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    const validationError = validateForm();
    if (validationError) {
      setError(validationError);
      return;
    }

    setLoading(true);

    try {
      const createData: AnimalCreateRequest = {
        animal_id: formData.animal_id!,
        name: formData.name!,
        species: formData.species!,
        breed: formData.breed!,
        date_of_birth: formData.date_of_birth!,
        weight: formData.weight!,
      };

      const response = await apiClient.post<Animal>('/animals/animals/', createData);
      const newAnimal = response.data;

      setSuccess('Animal created successfully! Redirecting...');
      setTimeout(() => {
        router.push(`/animals/${newAnimal.id}`);
      }, 1500);
    } catch (err: any) {
      const errorMessage =
        err?.response?.data?.detail ||
        err?.response?.data?.message ||
        err?.response?.data?.animal_id?.[0] ||
        'Failed to create animal. Please try again.';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center space-x-3">
          <Link href="/animals" className="text-blue-600 hover:text-blue-700">
            ← Animals
          </Link>
          <span className="text-gray-400">/</span>
          <h1 className="text-3xl font-bold text-gray-900">Add New Animal</h1>
        </div>

        {/* Form Card */}
        <div className="max-w-2xl">
          <div className="bg-white rounded-lg shadow p-8 space-y-6">
            {/* Alerts */}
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

            {success && (
              <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-lg flex items-start space-x-3">
                <span className="text-lg">✓</span>
                <div>{success}</div>
              </div>
            )}

            {/* Form */}
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Animal ID and Name */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="animal_id" className="block text-sm font-medium text-gray-700 mb-1">
                    Animal ID *
                  </label>
                  <input
                    id="animal_id"
                    type="text"
                    name="animal_id"
                    required
                    value={formData.animal_id || ''}
                    onChange={handleChange}
                    placeholder="e.g., C001"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition"
                    disabled={loading}
                  />
                </div>
                <div>
                  <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-1">
                    Name *
                  </label>
                  <input
                    id="name"
                    type="text"
                    name="name"
                    required
                    value={formData.name || ''}
                    onChange={handleChange}
                    placeholder="e.g., Bessie"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition"
                    disabled={loading}
                  />
                </div>
              </div>

              {/* Species and Breed */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="species" className="block text-sm font-medium text-gray-700 mb-1">
                    Species *
                  </label>
                  <select
                    id="species"
                    name="species"
                    value={formData.species || 'Cattle'}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition"
                    disabled={loading}
                  >
                    <option value="Cattle">Cattle</option>
                    <option value="Buffalo">Buffalo</option>
                    <option value="Goat">Goat</option>
                    <option value="Sheep">Sheep</option>
                    <option value="Pig">Pig</option>
                    <option value="Poultry">Poultry</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="breed" className="block text-sm font-medium text-gray-700 mb-1">
                    Breed *
                  </label>
                  <input
                    id="breed"
                    type="text"
                    name="breed"
                    required
                    value={formData.breed || ''}
                    onChange={handleChange}
                    placeholder="e.g., Holstein"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition"
                    disabled={loading}
                  />
                </div>
              </div>

              {/* Date of Birth and Weight */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="date_of_birth" className="block text-sm font-medium text-gray-700 mb-1">
                    Date of Birth *
                  </label>
                  <input
                    id="date_of_birth"
                    type="date"
                    name="date_of_birth"
                    required
                    value={formData.date_of_birth || ''}
                    onChange={handleChange}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition"
                    disabled={loading}
                  />
                </div>
                <div>
                  <label htmlFor="weight" className="block text-sm font-medium text-gray-700 mb-1">
                    Weight (kg) *
                  </label>
                  <input
                    id="weight"
                    type="number"
                    name="weight"
                    step="0.1"
                    min="0"
                    required
                    value={formData.weight || ''}
                    onChange={handleChange}
                    placeholder="e.g., 500"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition"
                    disabled={loading}
                  />
                </div>
              </div>

              {/* Form Actions */}
              <div className="flex items-center space-x-4 pt-4">
                <button
                  type="submit"
                  disabled={loading}
                  className="px-6 py-2 bg-green-600 hover:bg-green-700 disabled:bg-gray-400 text-white font-medium rounded-lg transition-colors"
                >
                  {loading ? (
                    <span className="flex items-center space-x-2">
                      <span className="animate-spin">⌛</span>
                      <span>Creating...</span>
                    </span>
                  ) : (
                    'Create Animal'
                  )}
                </button>
                <Link
                  href="/animals"
                  className="px-6 py-2 border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-50 transition-colors"
                >
                  Cancel
                </Link>
              </div>
            </form>

            {/* Help Text */}
            <div className="bg-blue-50 border border-blue-200 text-blue-700 px-4 py-3 rounded-lg text-sm">
              <p className="font-medium mb-2">ℹ️ Required Fields</p>
              <p>Fields marked with * are required to create an animal record.</p>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default NewAnimalPage;
