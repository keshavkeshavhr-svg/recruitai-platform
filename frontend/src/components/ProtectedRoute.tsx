import { Navigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import LoadingSpinner from './LoadingSpinner';

interface ProtectedRouteProps {
  children: React.ReactNode;
  requireAdmin?: boolean;
  requireApprovedRecruiter?: boolean;
}

/**
 * ProtectedRoute component ensures users are authenticated and authorized
 * before accessing protected pages.
 * 
 * @param requireAdmin - If true, only SUPER_ADMIN can access
 * @param requireApprovedRecruiter - If true, only APPROVED recruiters can access
 */
export default function ProtectedRoute({ 
  children, 
  requireAdmin = false,
  requireApprovedRecruiter = false 
}: ProtectedRouteProps) {
  const { user, loading, isAuthenticated, isAdmin, isApprovedRecruiter } = useAuth();

  // Show loading spinner while checking authentication
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <LoadingSpinner message="Checking authentication..." />
      </div>
    );
  }

  // Not authenticated - redirect to appropriate login
  if (!isAuthenticated) {
    if (requireAdmin) {
      return <Navigate to="/admin/login" replace />;
    }
    return <Navigate to="/recruiter/login" replace />;
  }

  // Require Super Admin access
  if (requireAdmin && !isAdmin) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 p-6">
        <div className="bg-white rounded-xl shadow-lg p-8 max-w-md text-center border border-gray-200">
          <div className="w-16 h-16 bg-danger-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="text-2xl">🚫</span>
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Access Denied</h2>
          <p className="text-gray-600 mb-6">
            This page requires Super Admin privileges.
          </p>
          <button
            onClick={() => window.location.href = '/'}
            className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 font-medium transition-colors"
          >
            Go to Home
          </button>
        </div>
      </div>
    );
  }

  // Require approved recruiter access
  if (requireApprovedRecruiter && !isApprovedRecruiter) {
    // Check specific status for appropriate message
    if (user?.status === 'PENDING') {
      return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50 p-6">
          <div className="bg-white rounded-xl shadow-lg p-8 max-w-md text-center border border-gray-200">
            <div className="w-16 h-16 bg-warning-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-2xl">⏳</span>
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Account Pending Approval</h2>
            <p className="text-gray-600 mb-6">
              Your recruiter account is currently awaiting Super Admin approval. 
              You'll be able to access the platform once your account is approved.
            </p>
            <button
              onClick={() => window.location.href = '/'}
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 font-medium transition-colors"
            >
              Go to Home
          </button>
          </div>
        </div>
      );
    }

    if (user?.status === 'REJECTED') {
      return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50 p-6">
          <div className="bg-white rounded-xl shadow-lg p-8 max-w-md text-center border border-gray-200">
            <div className="w-16 h-16 bg-danger-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-2xl">❌</span>
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Account Not Approved</h2>
            <p className="text-gray-600 mb-6">
              Your recruiter account has not been approved. Please contact the administrator for more information.
            </p>
            <button
              onClick={() => window.location.href = '/'}
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 font-medium transition-colors"
            >
              Go to Home
            </button>
          </div>
        </div>
      );
    }

    if (user?.status === 'SUSPENDED') {
      return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50 p-6">
          <div className="bg-white rounded-xl shadow-lg p-8 max-w-md text-center border border-gray-200">
            <div className="w-16 h-16 bg-danger-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-2xl">🔒</span>
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Account Suspended</h2>
            <p className="text-gray-600 mb-6">
              Your recruiter account has been suspended. Please contact the administrator.
            </p>
            <button
              onClick={() => window.location.href = '/'}
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 font-medium transition-colors"
            >
              Go to Home
            </button>
          </div>
        </div>
      );
    }

    // Default unauthorized
    return <Navigate to="/recruiter/login" replace />;
  }

  // User is authenticated and authorized
  return <>{children}</>;
}
