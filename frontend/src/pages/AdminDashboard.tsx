import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  FiUsers, 
  FiCheckCircle, 
  FiXCircle, 
  FiClock, 
  FiShield,
  FiLogOut,
  FiFilter,
  FiAlertTriangle
} from 'react-icons/fi';
import toast from 'react-hot-toast';
import LoadingSpinner from '@/components/LoadingSpinner';

interface User {
  id: string;
  email: string;
  full_name: string;
  phone: string | null;
  company: string | null;
  designation: string | null;
  experience_years: number | null;
  role: string;
  status: 'PENDING' | 'APPROVED' | 'REJECTED' | 'SUSPENDED';
  created_at: string;
  last_login: string | null;
}

export default function AdminDashboard() {
  const navigate = useNavigate();
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState<string | null>(null);
  const [filter, setFilter] = useState<string>('PENDING');
  const [selectedUser, setSelectedUser] = useState<User | null>(null);
  const [rejectionReason, setRejectionReason] = useState('');
  const [showRejectModal, setShowRejectModal] = useState(false);

  useEffect(() => {
    fetchUsers();
  }, [filter]);

  const getAuthToken = () => {
    return localStorage.getItem('auth_token');
  };

  const fetchUsers = async () => {
    setLoading(true);
    try {
      const token = getAuthToken();
      if (!token) {
        navigate('/admin/login');
        return;
      }

      const params = new URLSearchParams();
      if (filter !== 'ALL') {
        params.append('status_filter', filter);
      }
      params.append('role_filter', 'RECRUITER');

      const response = await fetch(`/api/auth/admin/users?${params}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.status === 401 || response.status === 403) {
        toast.error('Session expired. Please login again.');
        localStorage.removeItem('auth_token');
        localStorage.removeItem('user');
        navigate('/admin/login');
        return;
      }

      if (!response.ok) {
        throw new Error('Failed to fetch users');
      }

      const data = await response.json();
      setUsers(data.users || []);
    } catch (error) {
      console.error('Error fetching users:', error);
      toast.error('Failed to load users');
    } finally {
      setLoading(false);
    }
  };

  const handleAction = async (userId: string, action: 'approve' | 'reject' | 'suspend' | 'reactivate', reason?: string) => {
    setActionLoading(userId);
    try {
      const token = getAuthToken();
      if (!token) {
        navigate('/admin/login');
        return;
      }

      const response = await fetch('/api/auth/admin/users/manage', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: userId,
          action,
          rejection_reason: reason || null
        }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Action failed');
      }

      // Success
      toast.success(`User ${action}d successfully`);
      fetchUsers(); // Refresh list
      setShowRejectModal(false);
      setRejectionReason('');
      setSelectedUser(null);
    } catch (error: any) {
      console.error('Error performing action:', error);
      toast.error(error.message || 'Action failed');
    } finally {
      setActionLoading(null);
    }
  };

  const handleReject = (user: User) => {
    setSelectedUser(user);
    setShowRejectModal(true);
  };

  const confirmReject = () => {
    if (!selectedUser) return;
    if (!rejectionReason.trim()) {
      toast.error('Rejection reason is required');
      return;
    }
    handleAction(selectedUser.id, 'reject', rejectionReason);
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user');
    toast.success('Logged out successfully');
    navigate('/');
  };

  const stats = {
    total: users.length,
    pending: users.filter(u => u.status === 'PENDING').length,
    approved: users.filter(u => u.status === 'APPROVED').length,
    rejected: users.filter(u => u.status === 'REJECTED').length,
    suspended: users.filter(u => u.status === 'SUSPENDED').length,
  };

  const getStatusBadge = (status: string) => {
    const config = {
      PENDING: { bg: 'bg-warning-100', text: 'text-warning-700', label: 'Pending' },
      APPROVED: { bg: 'bg-success-100', text: 'text-success-700', label: 'Approved' },
      REJECTED: { bg: 'bg-danger-100', text: 'text-danger-700', label: 'Rejected' },
      SUSPENDED: { bg: 'bg-gray-100', text: 'text-gray-700', label: 'Suspended' },
    };
    const style = config[status as keyof typeof config] || config.PENDING;
    return (
      <span className={`px-3 py-1 rounded-full text-xs font-semibold ${style.bg} ${style.text}`}>
        {style.label}
      </span>
    );
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <LoadingSpinner message="Loading admin dashboard..." />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 shadow-sm">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-primary-600 rounded-lg flex items-center justify-center">
                <FiShield className="text-white" size={24} />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Super Admin Dashboard</h1>
                <p className="text-sm text-gray-600">Recruiter Management & Approval</p>
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 px-4 py-2 text-gray-700 hover:text-danger-600 transition-colors"
            >
              <FiLogOut size={20} />
              <span>Logout</span>
            </button>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        {/* Stats Cards */}
        <div className="grid md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-xl p-6 shadow-md border border-gray-100">
            <div className="flex items-center justify-between mb-2">
              <FiUsers className="text-primary-600" size={32} />
            </div>
            <p className="text-3xl font-bold text-gray-900">{stats.total}</p>
            <p className="text-sm text-gray-600">Total Recruiters</p>
          </div>

          <div className="bg-warning-50 rounded-xl p-6 shadow-md border border-warning-200">
            <div className="flex items-center justify-between mb-2">
              <FiClock className="text-warning-600" size={32} />
            </div>
            <p className="text-3xl font-bold text-warning-900">{stats.pending}</p>
            <p className="text-sm text-warning-700">Pending Approval</p>
          </div>

          <div className="bg-success-50 rounded-xl p-6 shadow-md border border-success-200">
            <div className="flex items-center justify-between mb-2">
              <FiCheckCircle className="text-success-600" size={32} />
            </div>
            <p className="text-3xl font-bold text-success-900">{stats.approved}</p>
            <p className="text-sm text-success-700">Approved</p>
          </div>

          <div className="bg-danger-50 rounded-xl p-6 shadow-md border border-danger-200">
            <div className="flex items-center justify-between mb-2">
              <FiXCircle className="text-danger-600" size={32} />
            </div>
            <p className="text-3xl font-bold text-danger-900">{stats.rejected + stats.suspended}</p>
            <p className="text-sm text-danger-700">Rejected/Suspended</p>
          </div>
        </div>

        {/* Filter Tabs */}
        <div className="bg-white rounded-xl shadow-md border border-gray-100 mb-6">
          <div className="flex items-center gap-2 p-4 border-b border-gray-100">
            <FiFilter className="text-gray-600" size={20} />
            <span className="font-semibold text-gray-900">Filter by Status:</span>
          </div>
          <div className="flex flex-wrap gap-2 p-4">
            {['PENDING', 'APPROVED', 'REJECTED', 'SUSPENDED', 'ALL'].map((status) => (
              <button
                key={status}
                onClick={() => setFilter(status)}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  filter === status
                    ? 'bg-primary-600 text-white shadow-md'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {status}
              </button>
            ))}
          </div>
        </div>

        {/* Users Table */}
        <div className="bg-white rounded-xl shadow-md border border-gray-100 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                    Recruiter
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                    Company
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                    Experience
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                    Registered
                  </th>
                  <th className="px-6 py-4 text-right text-xs font-semibold text-gray-700 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {users.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="px-6 py-12 text-center text-gray-500">
                      No recruiters found with status: {filter}
                    </td>
                  </tr>
                ) : (
                  users.map((user) => (
                    <tr key={user.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-6 py-4">
                        <div>
                          <p className="font-semibold text-gray-900">{user.full_name}</p>
                          <p className="text-sm text-gray-600">{user.email}</p>
                          {user.phone && <p className="text-xs text-gray-500">{user.phone}</p>}
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <div>
                          <p className="text-sm text-gray-900">{user.company || 'N/A'}</p>
                          <p className="text-xs text-gray-600">{user.designation || ''}</p>
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-sm text-gray-900">
                          {user.experience_years ? `${user.experience_years} years` : 'N/A'}
                        </p>
                      </td>
                      <td className="px-6 py-4">
                        {getStatusBadge(user.status)}
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-sm text-gray-600">
                          {new Date(user.created_at).toLocaleDateString()}
                        </p>
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex items-center justify-end gap-2">
                          {user.status === 'PENDING' && (
                            <>
                              <button
                                onClick={() => handleAction(user.id, 'approve')}
                                disabled={actionLoading === user.id}
                                className="inline-flex items-center gap-1 px-3 py-1.5 bg-success-600 text-white text-sm font-medium rounded-lg hover:bg-success-700 transition-colors disabled:opacity-50"
                              >
                                <FiCheckCircle size={16} />
                                Approve
                              </button>
                              <button
                                onClick={() => handleReject(user)}
                                disabled={actionLoading === user.id}
                                className="inline-flex items-center gap-1 px-3 py-1.5 bg-danger-600 text-white text-sm font-medium rounded-lg hover:bg-danger-700 transition-colors disabled:opacity-50"
                              >
                                <FiXCircle size={16} />
                                Reject
                              </button>
                            </>
                          )}
                          {user.status === 'APPROVED' && (
                            <button
                              onClick={() => handleAction(user.id, 'suspend')}
                              disabled={actionLoading === user.id}
                              className="inline-flex items-center gap-1 px-3 py-1.5 bg-warning-600 text-white text-sm font-medium rounded-lg hover:bg-warning-700 transition-colors disabled:opacity-50"
                            >
                              <FiAlertTriangle size={16} />
                              Suspend
                            </button>
                          )}
                          {user.status === 'SUSPENDED' && (
                            <button
                              onClick={() => handleAction(user.id, 'reactivate')}
                              disabled={actionLoading === user.id}
                              className="inline-flex items-center gap-1 px-3 py-1.5 bg-success-600 text-white text-sm font-medium rounded-lg hover:bg-success-700 transition-colors disabled:opacity-50"
                            >
                              <FiCheckCircle size={16} />
                              Reactivate
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Reject Modal */}
      {showRejectModal && selectedUser && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-6 z-50">
          <div className="bg-white rounded-xl shadow-2xl max-w-md w-full p-6">
            <h3 className="text-xl font-bold text-gray-900 mb-4">
              Reject Recruiter Application
            </h3>
            <p className="text-gray-600 mb-4">
              Rejecting: <span className="font-semibold">{selectedUser.full_name}</span>
            </p>
            <div className="mb-6">
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Rejection Reason <span className="text-danger-600">*</span>
              </label>
              <textarea
                value={rejectionReason}
                onChange={(e) => setRejectionReason(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
                rows={4}
                placeholder="Provide a reason for rejection..."
              />
            </div>
            <div className="flex gap-3">
              <button
                onClick={() => {
                  setShowRejectModal(false);
                  setRejectionReason('');
                  setSelectedUser(null);
                }}
                className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 font-medium transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={confirmReject}
                disabled={!rejectionReason.trim() || actionLoading === selectedUser.id}
                className="flex-1 px-4 py-2 bg-danger-600 text-white rounded-lg hover:bg-danger-700 font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {actionLoading === selectedUser.id ? 'Rejecting...' : 'Confirm Reject'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
