import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FiMail, FiLock, FiEye, FiEyeOff, FiArrowLeft, FiAlertCircle, FiShield, FiLayers } from 'react-icons/fi';
import toast from 'react-hot-toast';
import { useAuth } from '@/contexts/AuthContext';

export default function AdminLogin() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  const [formData, setFormData] = useState({
    email: '',
    password: ''
  });

  const [errors, setErrors] = useState<Record<string, string>>({});

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: '' }));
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
          toast.error('Incorrect admin credentials');
        } else if (response.status === 403) {
          toast.error('This account does not have admin privileges');
        } else {
          toast.error(data.detail || 'Login failed. Please try again.');
        }
        return;
      }

      const { access_token, user } = data;

      if (user.role !== 'SUPER_ADMIN') {
        toast.error('This account does not have admin privileges');
        return;
      }

      login(access_token, user);
      toast.success('Admin login successful!');
      navigate('/admin/dashboard');
      
    } catch (error) {
      console.error('Login error:', error);
      toast.error('Network error. Please check your connection and try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#1a1410] flex flex-col">
      {/* Header */}
      <div className="border-b border-[#2b2520] px-6 py-4">
        <div className="max-w-md mx-auto flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2 text-[#9b8f7e] hover:text-[#f4ebdd] transition-colors">
            <FiArrowLeft size={18} />
            <span className="text-[15px]">Home</span>
          </Link>
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 bg-[#f4ebdd] rounded-lg flex items-center justify-center">
              <FiShield className="text-[#1a1410]" size={16} />
            </div>
            <span className="text-[17px] font-medium text-[#f4ebdd]">Admin Portal</span>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="w-full max-w-md">
          {/* Warning Notice */}
          <div className="mb-8 border border-amber-900/30 bg-amber-950/20 rounded-lg p-4">
            <div className="flex items-start gap-3">
              <FiShield className="text-amber-500 flex-shrink-0 mt-0.5" size={18} />
              <div>
                <h3 className="text-[14px] font-[550] text-amber-100 mb-1">
                  Restricted access
                </h3>
                <p className="text-[13px] text-amber-200/70 leading-relaxed">
                  This portal is for authorized Super Administrators only. 
                  All access attempts are logged.
                </p>
              </div>
            </div>
          </div>

          {/* Title */}
          <div className="mb-8">
            <h1 className="text-[32px] font-[550] text-[#f4ebdd] tracking-[-0.01em] mb-2">
              Admin sign in
            </h1>
            <p className="text-[15px] text-[#9b8f7e]">
              Enter your administrator credentials
            </p>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Email */}
            <div>
              <label htmlFor="email" className="block text-[13px] font-medium text-[#b8afa3] mb-2">
                Admin email
              </label>
              <input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                className={`w-full px-3 py-2.5 bg-[#2b2520] border rounded-lg text-[15px] text-[#f4ebdd] placeholder-[#6b5e52] focus:outline-none focus:ring-2 focus:ring-offset-0 transition-all ${
                  errors.email 
                    ? 'border-red-500/50 focus:ring-red-500/30' 
                    : 'border-[#3d352c] focus:ring-[#4a3f2f] focus:border-transparent'
                }`}
                placeholder="admin@recruitai.com"
                disabled={loading}
                autoComplete="email"
              />
              {errors.email && (
                <p className="mt-1.5 text-[13px] text-red-400 flex items-center gap-1">
                  <FiAlertCircle size={14} />
                  {errors.email}
                </p>
              )}
            </div>

            {/* Password */}
            <div>
              <label htmlFor="password" className="block text-[13px] font-medium text-[#b8afa3] mb-2">
                Admin password
              </label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  id="password"
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  className={`w-full px-3 py-2.5 pr-10 bg-[#2b2520] border rounded-lg text-[15px] text-[#f4ebdd] placeholder-[#6b5e52] focus:outline-none focus:ring-2 focus:ring-offset-0 transition-all ${
                    errors.password 
                      ? 'border-red-500/50 focus:ring-red-500/30' 
                      : 'border-[#3d352c] focus:ring-[#4a3f2f] focus:border-transparent'
                  }`}
                  placeholder="Enter admin password"
                  disabled={loading}
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-[#6b5e52] hover:text-[#9b8f7e] transition-colors"
                  tabIndex={-1}
                >
                  {showPassword ? <FiEyeOff size={18} /> : <FiEye size={18} />}
                </button>
              </div>
              {errors.password && (
                <p className="mt-1.5 text-[13px] text-red-400 flex items-center gap-1">
                  <FiAlertCircle size={14} />
                  {errors.password}
                </p>
              )}
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={loading}
              className={`w-full bg-[#f4ebdd] text-[#1a1410] py-2.5 px-4 rounded-lg text-[15px] font-medium hover:bg-white focus:outline-none focus:ring-2 focus:ring-[#f4ebdd] focus:ring-offset-2 focus:ring-offset-[#1a1410] transition-all ${
                loading ? 'opacity-50 cursor-not-allowed' : ''
              }`}
            >
              {loading ? 'Authenticating...' : 'Access admin portal'}
            </button>
          </form>

          {/* Security Features */}
          <div className="mt-8 border border-[#2b2520] rounded-lg p-4 bg-[#2b2520]/30">
            <h3 className="text-[13px] font-medium text-[#b8afa3] mb-3">
              Security features
            </h3>
            <div className="grid grid-cols-2 gap-3 text-[12px]">
              <div className="flex items-center gap-2 text-emerald-400">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-400"></div>
                <span>256-bit encryption</span>
              </div>
              <div className="flex items-center gap-2 text-emerald-400">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-400"></div>
                <span>Activity logging</span>
              </div>
              <div className="flex items-center gap-2 text-emerald-400">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-400"></div>
                <span>IP monitoring</span>
              </div>
              <div className="flex items-center gap-2 text-emerald-400">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-400"></div>
                <span>Session control</span>
              </div>
            </div>
          </div>

          {/* Back to Recruiter */}
          <div className="mt-8 pt-8 border-t border-[#2b2520] text-center">
            <p className="text-[13px] text-[#6b5e52] mb-2">
              Not a Super Admin?
            </p>
            <Link 
              to="/recruiter/login" 
              className="inline-flex items-center gap-1.5 text-[14px] text-[#9b8f7e] hover:text-[#f4ebdd] transition-colors"
            >
              <FiLayers size={14} />
              <span>Recruiter portal</span>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
