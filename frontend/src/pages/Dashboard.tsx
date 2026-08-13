import { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FiTrendingUp, FiUsers, FiCheckCircle, FiAlertCircle } from 'react-icons/fi';
import { useScreenings } from '@/hooks/useApi';
import LoadingSpinner from '@/components/LoadingSpinner';
import Layout from '@/components/Layout';

export default function Dashboard() {
  const { data: screenings, loading, error, listScreenings } = useScreenings();

  useEffect(() => {
    listScreenings();
  }, []); // Empty dependency - only run once on mount

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-full">
          <LoadingSpinner message="Loading dashboard..." />
        </div>
      </Layout>
    );
  }

  if (error) {
    return (
      <Layout>
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <h2 className="text-red-900 font-bold mb-2">Error Loading Dashboard</h2>
          <p className="text-red-700 mb-4">{error.message}</p>
          {error.details && (
            <p className="text-red-600 text-sm mb-4">Details: {error.details}</p>
          )}
          <button
            onClick={() => listScreenings()}
            className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
          >
            Try Again
          </button>
        </div>
      </Layout>
    );
  }

  const screeningList = Array.isArray(screenings) ? screenings : [];
  const totalCandidates = screeningList.reduce((sum, s: any) => sum + (s.total_candidates || 0), 0);
  const shortlistedCandidates = screeningList.reduce((sum, s: any) => sum + (s.shortlisted_count || 0), 0);

  const stats = [
    {
      icon: FiTrendingUp,
      label: 'Total Screenings',
      value: screeningList.length,
      color: 'bg-primary-50 text-primary-600',
    },
    {
      icon: FiUsers,
      label: 'Total Candidates',
      value: totalCandidates,
      color: 'bg-success-50 text-success-600',
    },
    {
      icon: FiCheckCircle,
      label: 'Shortlisted',
      value: shortlistedCandidates,
      color: 'bg-blue-50 text-blue-600',
    },
    {
      icon: FiAlertCircle,
      label: 'Review Needed',
      value: Math.max(0, totalCandidates - shortlistedCandidates),
      color: 'bg-warning-50 text-warning-600',
    },
  ];

  return (
    <Layout>
      <div className="space-y-8">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-2">Welcome back! Here's your screening overview.</p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {stats.map((stat, idx) => (
            <div
              key={idx}
              className="bg-white rounded-lg shadow-md p-6 border border-gray-100"
            >
              <div className={`inline-flex items-center justify-center w-12 h-12 rounded-lg ${stat.color} mb-4`}>
                <stat.icon size={24} />
              </div>
              <p className="text-sm font-medium text-gray-600">{stat.label}</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{stat.value}</p>
            </div>
          ))}
        </div>

        {/* Recent Screenings */}
        <div className="bg-white rounded-lg shadow-md border border-gray-100">
          <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
            <h2 className="text-lg font-bold text-gray-900">Recent Screenings</h2>
            <Link
              to="/screenings/create"
              className="text-primary-600 hover:text-primary-700 font-medium text-sm"
            >
              Create New →
            </Link>
          </div>

          {screeningList.length === 0 ? (
            <div className="p-12 text-center">
              <p className="text-gray-600">No screenings yet. Create one to get started.</p>
              <Link
                to="/screenings/create"
                className="inline-block mt-4 px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-all duration-200"
              >
                Create First Screening
              </Link>
            </div>
          ) : (
            <div className="divide-y divide-gray-100">
              {screeningList.slice(0, 5).map((screening: any) => (
                <div
                  key={screening.screening_id}
                  className="px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition-all duration-200"
                >
                  <div className="flex-1">
                    <h3 className="font-medium text-gray-900">{screening.screening_name}</h3>
                    <p className="text-sm text-gray-600">{screening.job_title}</p>
                  </div>
                  <div className="text-right mr-4">
                    <p className="text-sm font-medium text-gray-900">
                      {screening.total_candidates || 0} candidates
                    </p>
                    <p className="text-xs text-gray-500">
                      {screening.shortlisted_count || 0} shortlisted
                    </p>
                  </div>
                  <Link
                    to={`/screenings/${screening.screening_id}`}
                    className="px-4 py-2 text-primary-600 hover:bg-primary-50 rounded-lg transition-all duration-200 font-medium"
                  >
                    View
                  </Link>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}
