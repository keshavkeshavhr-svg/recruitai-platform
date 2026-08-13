import { useState } from 'react';
import { FiSave, FiRotateCcw } from 'react-icons/fi';
import toast from 'react-hot-toast';
import Layout from '@/components/Layout';

export default function Settings() {
  const [settings, setSettings] = useState({
    // API Settings
    apiUrl: localStorage.getItem('apiUrl') || 'http://localhost:8000',
    apiTimeout: localStorage.getItem('apiTimeout') || '30',

    // Display Settings
    itemsPerPage: localStorage.getItem('itemsPerPage') || '20',
    theme: localStorage.getItem('theme') || 'light',
    language: localStorage.getItem('language') || 'en',

    // Scoring Settings
    minScoreThreshold: localStorage.getItem('minScoreThreshold') || '60',
    shortlistCutoff: localStorage.getItem('shortlistCutoff') || '70',

    // Notification Settings
    emailNotifications: localStorage.getItem('emailNotifications') === 'true',
    desktopNotifications: localStorage.getItem('desktopNotifications') === 'true',
    notifyOnComplete: localStorage.getItem('notifyOnComplete') === 'true',

    // Export Settings
    exportFormat: localStorage.getItem('exportFormat') || 'pdf',
    includeEvidence: localStorage.getItem('includeEvidence') === 'true',
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    const checked = (e.target as HTMLInputElement).checked;

    setSettings((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
  };

  const handleSave = async () => {
    try {
      // Save to localStorage
      Object.entries(settings).forEach(([key, value]) => {
        localStorage.setItem(key, String(value));
      });

      toast.success('Settings saved successfully!');
    } catch (error) {
      toast.error('Failed to save settings');
    }
  };

  const handleReset = () => {
    localStorage.clear();
    setSettings({
      apiUrl: 'http://localhost:8000',
      apiTimeout: '30',
      itemsPerPage: '20',
      theme: 'light',
      language: 'en',
      minScoreThreshold: '60',
      shortlistCutoff: '70',
      emailNotifications: false,
      desktopNotifications: false,
      notifyOnComplete: false,
      exportFormat: 'pdf',
      includeEvidence: false,
    });
    toast.success('Settings reset to defaults');
  };

  return (
    <Layout>
      <div className="max-w-4xl space-y-8">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
          <p className="text-gray-600 mt-2">Manage your RecruitAI preferences and configuration</p>
        </div>

        {/* API Configuration */}
        <div className="bg-white rounded-lg shadow-md border border-gray-100 p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-6">API Configuration</h2>
          <div className="space-y-4">
            <div>
              <label htmlFor="apiUrl" className="block text-sm font-medium text-gray-700 mb-2">
                API Base URL
              </label>
              <input
                type="text"
                id="apiUrl"
                name="apiUrl"
                value={settings.apiUrl}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <p className="text-xs text-gray-500 mt-1">The base URL for RecruitAI API requests</p>
            </div>

            <div>
              <label htmlFor="apiTimeout" className="block text-sm font-medium text-gray-700 mb-2">
                Request Timeout (seconds)
              </label>
              <input
                type="number"
                id="apiTimeout"
                name="apiTimeout"
                value={settings.apiTimeout}
                onChange={handleChange}
                min="5"
                max="120"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
          </div>
        </div>

        {/* Display Settings */}
        <div className="bg-white rounded-lg shadow-md border border-gray-100 p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Display Settings</h2>
          <div className="space-y-4">
            <div>
              <label htmlFor="itemsPerPage" className="block text-sm font-medium text-gray-700 mb-2">
                Items Per Page
              </label>
              <select
                id="itemsPerPage"
                name="itemsPerPage"
                value={settings.itemsPerPage}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="10">10</option>
                <option value="20">20</option>
                <option value="50">50</option>
                <option value="100">100</option>
              </select>
            </div>

            <div>
              <label htmlFor="theme" className="block text-sm font-medium text-gray-700 mb-2">
                Theme
              </label>
              <select
                id="theme"
                name="theme"
                value={settings.theme}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="light">Light</option>
                <option value="dark">Dark</option>
                <option value="auto">Auto</option>
              </select>
            </div>

            <div>
              <label htmlFor="language" className="block text-sm font-medium text-gray-700 mb-2">
                Language
              </label>
              <select
                id="language"
                name="language"
                value={settings.language}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="en">English</option>
                <option value="es">Spanish</option>
                <option value="fr">French</option>
                <option value="de">German</option>
              </select>
            </div>
          </div>
        </div>

        {/* Scoring Settings */}
        <div className="bg-white rounded-lg shadow-md border border-gray-100 p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Scoring Thresholds</h2>
          <div className="space-y-4">
            <div>
              <label htmlFor="minScoreThreshold" className="block text-sm font-medium text-gray-700 mb-2">
                Minimum Score Threshold (%)
              </label>
              <input
                type="number"
                id="minScoreThreshold"
                name="minScoreThreshold"
                value={settings.minScoreThreshold}
                onChange={handleChange}
                min="0"
                max="100"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <p className="text-xs text-gray-500 mt-1">Candidates below this score are filtered out</p>
            </div>

            <div>
              <label htmlFor="shortlistCutoff" className="block text-sm font-medium text-gray-700 mb-2">
                Shortlist Cutoff Score (%)
              </label>
              <input
                type="number"
                id="shortlistCutoff"
                name="shortlistCutoff"
                value={settings.shortlistCutoff}
                onChange={handleChange}
                min="0"
                max="100"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <p className="text-xs text-gray-500 mt-1">Candidates above this score are automatically shortlisted</p>
            </div>
          </div>
        </div>

        {/* Notification Settings */}
        <div className="bg-white rounded-lg shadow-md border border-gray-100 p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Notifications</h2>
          <div className="space-y-4">
            <div className="flex items-center">
              <input
                type="checkbox"
                id="emailNotifications"
                name="emailNotifications"
                checked={settings.emailNotifications}
                onChange={handleChange}
                className="w-4 h-4 text-primary-600 rounded cursor-pointer"
              />
              <label htmlFor="emailNotifications" className="ml-3 cursor-pointer">
                <span className="text-sm font-medium text-gray-900">Email Notifications</span>
                <p className="text-xs text-gray-500">Get notified via email for important events</p>
              </label>
            </div>

            <div className="flex items-center">
              <input
                type="checkbox"
                id="desktopNotifications"
                name="desktopNotifications"
                checked={settings.desktopNotifications}
                onChange={handleChange}
                className="w-4 h-4 text-primary-600 rounded cursor-pointer"
              />
              <label htmlFor="desktopNotifications" className="ml-3 cursor-pointer">
                <span className="text-sm font-medium text-gray-900">Desktop Notifications</span>
                <p className="text-xs text-gray-500">Get browser notifications for updates</p>
              </label>
            </div>

            <div className="flex items-center">
              <input
                type="checkbox"
                id="notifyOnComplete"
                name="notifyOnComplete"
                checked={settings.notifyOnComplete}
                onChange={handleChange}
                className="w-4 h-4 text-primary-600 rounded cursor-pointer"
              />
              <label htmlFor="notifyOnComplete" className="ml-3 cursor-pointer">
                <span className="text-sm font-medium text-gray-900">Notify on Screening Complete</span>
                <p className="text-xs text-gray-500">Notify when screening analysis is finished</p>
              </label>
            </div>
          </div>
        </div>

        {/* Export Settings */}
        <div className="bg-white rounded-lg shadow-md border border-gray-100 p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Export Settings</h2>
          <div className="space-y-4">
            <div>
              <label htmlFor="exportFormat" className="block text-sm font-medium text-gray-700 mb-2">
                Default Export Format
              </label>
              <select
                id="exportFormat"
                name="exportFormat"
                value={settings.exportFormat}
                onChange={handleChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="pdf">PDF</option>
                <option value="csv">CSV</option>
                <option value="json">JSON</option>
                <option value="xlsx">Excel</option>
              </select>
            </div>

            <div className="flex items-center">
              <input
                type="checkbox"
                id="includeEvidence"
                name="includeEvidence"
                checked={settings.includeEvidence}
                onChange={handleChange}
                className="w-4 h-4 text-primary-600 rounded cursor-pointer"
              />
              <label htmlFor="includeEvidence" className="ml-3 cursor-pointer">
                <span className="text-sm font-medium text-gray-900">Include Evidence in Exports</span>
                <p className="text-xs text-gray-500">Add supporting evidence to exported reports</p>
              </label>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-3 sticky bottom-0 bg-white p-6 border-t border-gray-200 rounded-lg">
          <button
            onClick={handleReset}
            className="flex items-center gap-2 px-6 py-3 border border-gray-300 text-gray-900 font-medium rounded-lg hover:bg-gray-50 transition-all duration-200"
          >
            <FiRotateCcw size={20} />
            Reset to Defaults
          </button>
          <button
            onClick={handleSave}
            className="flex-1 flex items-center justify-center gap-2 px-6 py-3 bg-primary-600 text-white font-medium rounded-lg hover:bg-primary-700 transition-all duration-200"
          >
            <FiSave size={20} />
            Save Settings
          </button>
        </div>
      </div>
    </Layout>
  );
}
