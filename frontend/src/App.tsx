import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { AuthProvider } from '@/contexts/AuthContext';
import ProtectedRoute from '@/components/ProtectedRoute';

// Public Pages
import Homepage from '@/pages/Homepage';
import RecruiterLogin from '@/pages/RecruiterLogin';
import RecruiterRegister from '@/pages/RecruiterRegister';
import AdminLogin from '@/pages/AdminLogin';

// Protected Recruiter Pages
import Dashboard from '@/pages/Dashboard';
import CreateScreening from '@/pages/CreateScreening';
import UploadResumes from '@/pages/UploadResumes';
import ScreeningResults from '@/pages/ScreeningResults';
import ScreeningsList from '@/pages/Screenings';
import CandidateDetail from '@/pages/CandidateDetail';
import ComparisonView from '@/pages/ComparisonView';
import Settings from '@/pages/Settings';

// Admin Pages
import AdminDashboard from '@/pages/AdminDashboard';

// Other
import NotFound from '@/pages/NotFound';

export default function App() {
  return (
    <>
      <Router>
        <AuthProvider>
          <Routes>
            {/* Public Routes */}
            <Route path="/" element={<Homepage />} />
            <Route path="/recruiter/login" element={<RecruiterLogin />} />
            <Route path="/recruiter/register" element={<RecruiterRegister />} />
            <Route path="/admin/login" element={<AdminLogin />} />

            {/* Protected Recruiter Routes - Require APPROVED status */}
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute requireApprovedRecruiter>
                  <Dashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/screenings"
              element={
                <ProtectedRoute requireApprovedRecruiter>
                  <ScreeningsList />
                </ProtectedRoute>
              }
            />
            <Route
              path="/screenings/create"
              element={
                <ProtectedRoute requireApprovedRecruiter>
                  <CreateScreening />
                </ProtectedRoute>
              }
            />
            <Route
              path="/screenings/:screeningId/upload"
              element={
                <ProtectedRoute requireApprovedRecruiter>
                  <UploadResumes />
                </ProtectedRoute>
              }
            />
            <Route
              path="/screenings/:screeningId"
              element={
                <ProtectedRoute requireApprovedRecruiter>
                  <ScreeningResults />
                </ProtectedRoute>
              }
            />
            <Route
              path="/screenings/:screeningId/compare"
              element={
                <ProtectedRoute requireApprovedRecruiter>
                  <ComparisonView />
                </ProtectedRoute>
              }
            />
            <Route
              path="/candidates/:candidateId"
              element={
                <ProtectedRoute requireApprovedRecruiter>
                  <CandidateDetail />
                </ProtectedRoute>
              }
            />
            <Route
              path="/settings"
              element={
                <ProtectedRoute requireApprovedRecruiter>
                  <Settings />
                </ProtectedRoute>
              }
            />

            {/* Protected Admin Routes */}
            <Route
              path="/admin/dashboard"
              element={
                <ProtectedRoute requireAdmin>
                  <AdminDashboard />
                </ProtectedRoute>
              }
            />

            {/* Catch all - 404 */}
            <Route path="*" element={<NotFound />} />
          </Routes>
        </AuthProvider>
      </Router>

      {/* Toast notifications */}
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#363636',
            color: '#fff',
          },
        }}
      />
    </>
  );
}
