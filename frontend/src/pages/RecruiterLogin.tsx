import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FiMail, FiLock, FiEye, FiEyeOff, FiArrowLeft, FiAlertCircle, FiClock, FiXCircle, FiShield, FiLayers } from 'react-icons/fi';
import toast from 'react-hot-toast';
import { useAuth } from '@/contexts/AuthContext';

export default function RecruiterLogin() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [accountStatus, setAccountStatus] = useState<'pending' | 'rejected' | 'suspended' | null>(null);
  const [statusMessage, setStatusMessage] = useState('');

  const [formData, setFormData] = useState({
    email: '',
    password: '',
    rememberMe: false
  });

  const [errors, setErrors] = useState<Record<string, string>>({});

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: '' }));
    }
    if (accountStatus) {
      setAccountStatus(null);
      setStatusMessage('');
    }
  };

  const validateForm = () => {
    const newErrors: Record<string, string> = {};
    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    }
    if (!formData.password) {
      newErrors.password = 'Password is required';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validateForm()) return;

    setLoading(true);
    setAccountStatus(null);
    setStatusMessage('');

    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: formData.email.toLowerCase().trim(),
          password: formData.password,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        if (response.status === 401) {
          setErrors({ password: 'Incorrect email or password' });
          toast.error('Incorrect email or password');
        } else if (response.status === 403) {
          const detail = data.detail || '';
          if (detail.includes('awaiting Super Admin approval')) {
            setAccountStatus('pending');
            setStatusMessage(detail);
          } else if (detail.includes('not been approved') || detail.includes('Reason:')) {
            setAccountStatus('rejected');
            setStatusMessage(detail);
          } else if (detail.includes('suspended')) {
            setAccountStatus('suspended');
            setStatusMessage(detail);
          } else {
            toast.error(detail || 'Access denied');
          }
        } else {
          toast.error(data.detail || 'Login failed. Please try again.');
        }
        return;
      }

      const { access_token, user } = data;
      login(access_token, user);
      toast.success('Login successful!');
      navigate('/dashboard');
      
    } catch (error) {
      console.error('Login error:', error);
      toast.error('Network error. Please check your connection and try again.');
    } finally {
      setLoading(false);
    }
  };

  const renderStatusMessage = () => {
    if (!accountStatus) return null;

    const statusConfig = {
      pending: {
        icon: <FiClock size={20} />,
        bgColor: 'bg-amber-50',
        borderColor: 'border-amber-200',
        textColor: 'text-amber-900',
        iconColor: 'text-amber-600',
        title: 'Account pending approval',
        defaultMessage: 'Your recruiter account is currently awaiting Super Admin approval.'
      },
      rejected: {
        icon: <FiXCircle size={20} />,
        bgColor: 'bg-red-50',
        borderColor: 'border-red-200',
        textColor: 'text-red-900',
        iconColor: 'text-red-600',
        title: 'Account not approved',
        defaultMessage: 'Your recruiter account has not been approved. Please contact the administrator.'
      },
      suspended: {
        icon: <FiShield size={20} />,
        bgColor: 'bg-red-50',
        borderColor: 'border-red-200',
        textColor: 'text-red-900',
        iconColor: 'text-red-600',
        title: 'Account suspended',
        defaultMessage: 'Your recruiter account has been suspended. Please contact the administrator.'
      }
    };

    const config = statusConfig[accountStatus];

    return (
      <div className={`${config.bgColor} border ${config.borderColor} rounded-lg p-4 mb-6`}>
        <div className="flex items-start gap-3">
          <div className={`${config.iconColor} flex-shrink-0 mt-0.5`}>
            {config.icon}
          </div>
          <div className="flex-1">
            <h3 className={`text-[15px] font-[550] ${config.textColor} mb-1`}>
              {config.title}
            </h3>
            <p className={`text-[14px] ${config.textColor} leading-relaxed`}>
              {statusMessage || config.defaultMessage}
            </p>
            {accountStatus === 'pending' && (
              <p className={`text-[13px] ${config.textColor} mt-2`}>
                Typically takes 1-2 business days.
              </p>
            )}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-[#fcfbfa] flex flex-col">
      {/* Header */}
      <div className="border-b border-[#e8e5e1] px-6 py-4">
        <div className="max-w-md mx-auto flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2 text-[#6b5e52] hover:text-[#2b1f13] transition-colors">
            <FiArrowLeft size={18} />
            <span className="text-[15px]">Home</span>
          </Link>
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 bg-[#2b1f13] rounded-lg flex items-center justify-center">
              <FiLayers className="text-[#f4ebdd]" size={16} />
            </div>
            <span className="text-[17px] font-medium text-[#2b1f13]">RecruitAI</span>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="w-full max-w-md">
          {/* Title */}
          <div className="mb-8">
            <h1 className="text-[32px] font-[550] text-[#2b1f13] tracking-[-0.01em] mb-2">
              Welcome back
            </h1>
            <p className="text-[15px] text-[#6b5e52]">
              Sign in to your recruiter account
            </p>
          </div>

          {/* Status Message */}
          {renderStatusMessage()}

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Email */}
            <div>
              <label htmlFor="email" className="block text-[13px] font-medium text-[#2b1f13] mb-2">
                Email
              </label>
              <input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                className={`w-full px-3 py-2.5 border rounded-lg text-[15px] focus:outline-none focus:ring-2 focus:ring-offset-0 transition-all ${
                  errors.email 
                    ? 'border-red-300 focus:ring-red-200 bg-red-50' 
                    : 'border-[#d4cdc3] focus:ring-[#b8afa3] focus:border-transparent'
                }`}
                placeholder="name@company.com"
                disabled={loading}
                autoComplete="email"
              />
              {errors.email && (
                <p className="mt-1.5 text-[13px] text-red-600 flex items-center gap-1">
                  <FiAlertCircle size={14} />
                  {errors.email}
                </p>
              )}
            </div>

            {/* Password */}
            <div>
              <label htmlFor="password" className="block text-[13px] font-medium text-[#2b1f13] mb-2">
                Password
              </label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  id="password"
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  className={`w-full px-3 py-2.5 pr-10 border rounded-lg text-[15px] focus:outline-none focus:ring-2 focus:ring-offset-0 transition-all ${
                    errors.password 
                      ? 'border-red-300 focus:ring-red-200 bg-red-50' 
                      : 'border-[#d4cdc3] focus:ring-[#b8afa3] focus:border-transparent'
                  }`}
                  placeholder="Enter your password"
                  disabled={loading}
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-[#9b8f7e] hover:text-[#6b5e52] transition-colors"
                  tabIndex={-1}
                >
                  {showPassword ? <FiEyeOff size={18} /> : <FiEye size={18} />}
                </button>
              </div>
              {errors.password && (
                <p className="mt-1.5 text-[13px] text-red-600 flex items-center gap-1">
                  <FiAlertCircle size={14} />
                  {errors.password}
                </p>
              )}
            </div>

            {/* Remember & Forgot */}
            <div className="flex items-center justify-between">
              <label className="flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  id="rememberMe"
                  name="rememberMe"
                  checked={formData.rememberMe}
                  onChange={handleChange}
                  className="w-4 h-4 border-[#d4cdc3] rounded focus:ring-[#b8afa3] text-[#2b1f13] cursor-pointer"
                  disabled={loading}
                />
                <span className="ml-2 text-[14px] text-[#6b5e52]">
                  Remember me
                </span>
              </label>
              <a href="#" className="text-[14px] text-[#6b5e52] hover:text-[#2b1f13] transition-colors">
                Forgot password?
              </a>
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={loading || accountStatus !== null}
              className={`w-full bg-[#2b1f13] text-[#f4ebdd] py-2.5 px-4 rounded-lg text-[15px] font-medium hover:bg-[#1a1410] focus:outline-none focus:ring-2 focus:ring-[#2b1f13] focus:ring-offset-2 transition-all ${
                loading || accountStatus !== null ? 'opacity-50 cursor-not-allowed' : ''
              }`}
            >
              {loading ? 'Signing in...' : 'Sign in'}
            </button>
          </form>

          {/* Register Link */}
          <div className="mt-6 text-center">
            <p className="text-[14px] text-[#6b5e52]">
              Don't have an account?{' '}
              <Link to="/recruiter/register" className="text-[#2b1f13] hover:underline font-medium">
                Sign up
              </Link>
            </p>
          </div>

          {/* Admin Link */}
          <div className="mt-8 pt-8 border-t border-[#e8e5e1] text-center">
            <p className="text-[13px] text-[#9b8f7e] mb-2">
              Super Admin?
            </p>
            <Link 
              to="/admin/login" 
              className="inline-flex items-center gap-1.5 text-[14px] text-[#6b5e52] hover:text-[#2b1f13] transition-colors"
            >
              <FiShield size={14} />
              <span>Admin portal</span>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
