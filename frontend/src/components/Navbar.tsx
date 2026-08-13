import { FiBell, FiUser, FiSearch } from 'react-icons/fi';
import { useAppStore } from '@/store';

export default function Navbar() {
  const setSidebarOpen = useAppStore((state) => state.setSidebarOpen);

  return (
    <nav className="bg-white border-b border-gray-200 px-8 py-4 flex items-center justify-between">
      {/* Search Bar */}
      <div className="flex-1 max-w-md">
        <div className="relative">
          <FiSearch className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Search screenings, candidates..."
            className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          />
        </div>
      </div>

      {/* Right Actions */}
      <div className="flex items-center gap-6 ml-8">
        {/* Notifications */}
        <button className="relative p-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-all duration-200">
          <FiBell size={20} />
          <span className="absolute top-1 right-1 w-2 h-2 bg-danger-500 rounded-full" />
        </button>

        {/* User Profile */}
        <button className="flex items-center gap-3 px-4 py-2 hover:bg-gray-100 rounded-lg transition-all duration-200">
          <div className="w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center text-white font-bold">
            R
          </div>
          <div className="hidden sm:block">
            <p className="text-sm font-medium text-gray-900">Recruiter</p>
            <p className="text-xs text-gray-500">Admin</p>
          </div>
        </button>
      </div>
    </nav>
  );
}
