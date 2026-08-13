import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FiEye, FiTrash2, FiPlus, FiFilter, FiSearch } from 'react-icons/fi';
import toast from 'react-hot-toast';
import { useScreenings } from '@/hooks/useApi';
import Layout from '@/components/Layout';
import LoadingSpinner from '@/components/LoadingSpinner';
import { formatDate } from '@/utils/helpers';

export default function ScreeningsList() {
  const { data: screeningsData, loading, listScreenings } = useScreenings();
  const [screenings, setScreenings] = useState<any[]>([]);
  const [filteredScreenings, setFilteredScreenings] = useState<any[]>([]);
  const [searchText, setSearchText] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');

  useEffect(() => {
    listScreenings()
      .then((data) => {
        const list = Array.isArray(data) ? data : [];
        setScreenings(list);
        setFilteredScreenings(list);
      })
      .catch((err) => toast.error('Failed to load screenings'));
  }, [listScreenings]);

  useEffect(() => {
    let filtered = screenings;

    // Filter by status
    if (filterStatus !== 'all') {
      filtered = filtered.filter((s) => s.status === filterStatus);
    }

    // Filter by search text
    if (searchText) {
      filtered = filtered.filter(
        (s) =>
          s.screening_name.toLowerCase().includes(searchText.toLowerCase()) ||
          s.job_title.toLowerCase().includes(searchText.toLowerCase())
      );
    }

    setFilteredScreenings(filtered);
  }, [searchText, filterStatus, screenings]);

  const handleDelete = async (screeningId: string) => {
    if (confirm('Are you sure you want to delete this screening?')) {
      try {
        // In a real app, this would call an API endpoint
        setScreenings((prev) => prev.filter((s) => s.screening_id !== screeningId));
        toast.success('Screening deleted');
      } catch (err) {
        toast.error('Failed to delete screening');
      }
    }
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-full">
          <LoadingSpinner message="Loading screenings..." />
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-8">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Screenings</h1>
            <p className="text-gray-600 mt-2">Manage and view all your recruitment screenings</p>
          </div>
          <Link
            to="/screenings/create"
            className="flex items-center gap-2 px-6 py-3 bg-primary-600 text-white font-medium rounded-lg hover:bg-primary-700 transition-all duration-200"
          >
            <FiPlus size={20} />
            New Screening
          </Link>
        </div>

        {/* Search & Filter */}
        <div className="bg-white rounded-lg shadow-md p-4 border border-gray-100 space-y-4">
          {/* Search */}
          <div className="relative">
            <FiSearch className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
            <input
              type="text"
              placeholder="Search screenings..."
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>

          {/* Filter */}
          <div className="flex items-center gap-2">
            <FiFilter size={20} className="text-gray-600" />
            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="all">All Status</option>
              <option value="created">Created</option>
              <option value="processing">Processing</option>
              <option value="completed">Completed</option>
              <option value="failed">Failed</option>
            </select>
          </div>
        </div>

        {/* Results Count */}
        <p className="text-sm text-gray-600">
          Showing {filteredScreenings.length} of {screenings.length} screening{screenings.length !== 1 ? 's' : ''}
        </p>

        {/* Screenings Table */}
        <div className="bg-white rounded-lg shadow-md border border-gray-100 overflow-hidden">
          {filteredScreenings.length === 0 ? (
            <div className="p-12 text-center">
              <p className="text-gray-600 mb-4">No screenings found</p>
              <Link
                to="/screenings/create"
                className="text-primary-600 hover:underline font-medium"
              >
                Create your first screening
              </Link>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-200 bg-gray-50">
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                      Screening Name
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                      Job Title
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                      Status
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                      Candidates
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                      Created
                    </th>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {filteredScreenings.map((screening) => (
                    <tr key={screening.screening_id} className="hover:bg-gray-50 transition-all">
                      <td className="px-6 py-4">
                        <p className="font-medium text-gray-900">{screening.screening_name}</p>
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-gray-700">{screening.job_title}</p>
                      </td>
                      <td className="px-6 py-4">
                        <span
                          className={`inline-block px-3 py-1 rounded-full text-xs font-semibold ${
                            screening.status === 'completed'
                              ? 'bg-success-100 text-success-800'
                              : screening.status === 'processing'
                                ? 'bg-primary-100 text-primary-800'
                                : screening.status === 'failed'
                                  ? 'bg-danger-100 text-danger-800'
                                  : 'bg-gray-100 text-gray-800'
                          }`}
                        >
                          {screening.status}
                        </span>
                      </td>
                      <td className="px-6 py-4">
                        <div>
                          <p className="text-sm font-medium text-gray-900">
                            {screening.total_candidates || 0}
                          </p>
                          <p className="text-xs text-gray-500">
                            {screening.shortlisted_count || 0} shortlisted
                          </p>
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-sm text-gray-600">{formatDate(screening.created_at)}</p>
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-2">
                          <Link
                            to={`/screenings/${screening.screening_id}`}
                            className="inline-flex items-center gap-1 px-3 py-2 text-sm text-primary-600 hover:bg-primary-50 rounded transition-all duration-200"
                          >
                            <FiEye size={16} />
                            View
                          </Link>
                          <button
                            onClick={() => handleDelete(screening.screening_id)}
                            className="inline-flex items-center gap-1 px-3 py-2 text-sm text-danger-600 hover:bg-danger-50 rounded transition-all duration-200"
                          >
                            <FiTrash2 size={16} />
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}
