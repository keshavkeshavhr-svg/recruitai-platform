import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FiArrowRight } from 'react-icons/fi';
import toast from 'react-hot-toast';
import { useScreenings } from '@/hooks/useApi';
import Layout from '@/components/Layout';
import LoadingSpinner from '@/components/LoadingSpinner';

export default function CreateScreening() {
  const navigate = useNavigate();
  const { createScreening, loading } = useScreenings();
  const [formData, setFormData] = useState({
    screening_name: '',
    job_description: '',
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.screening_name.trim()) {
      toast.error('Please enter a screening name');
      return;
    }

    if (!formData.job_description.trim()) {
      toast.error('Please enter a job description');
      return;
    }

    try {
      const response = await createScreening({
        screening_name: formData.screening_name,
        job_description: formData.job_description,
      });

      toast.success('Screening created successfully!');
      navigate(`/screenings/${response.screening_id}/upload`);
    } catch (err: any) {
      toast.error(err.message || 'Failed to create screening');
    }
  };

  return (
    <Layout>
      <div className="max-w-3xl">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Create New Screening</h1>
          <p className="text-gray-600 mt-2">
            Set up a new job screening and upload resumes to analyze.
          </p>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Screening Name */}
          <div>
            <label htmlFor="screening_name" className="block text-sm font-medium text-gray-900 mb-2">
              Screening Name *
            </label>
            <input
              type="text"
              id="screening_name"
              name="screening_name"
              value={formData.screening_name}
              onChange={handleChange}
              placeholder="e.g., Senior Backend Engineer - Q4 2024"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            />
            <p className="text-xs text-gray-500 mt-1">
              Give this screening a descriptive name for easy reference
            </p>
          </div>

          {/* Job Description */}
          <div>
            <label htmlFor="job_description" className="block text-sm font-medium text-gray-900 mb-2">
              Job Description *
            </label>
            <textarea
              id="job_description"
              name="job_description"
              value={formData.job_description}
              onChange={handleChange}
              placeholder="Paste the complete job description here, including requirements, responsibilities, and preferred qualifications..."
              rows={12}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
            />
            <p className="text-xs text-gray-500 mt-1">
              Include required skills, years of experience, responsibilities, and any other relevant information
            </p>
          </div>

          {/* Tips */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <h3 className="font-medium text-blue-900 mb-2">Tips for better results:</h3>
            <ul className="text-sm text-blue-800 space-y-1">
              <li>• Be specific about required vs. preferred skills</li>
              <li>• Include years of experience requirements</li>
              <li>• Mention specific technologies or tools</li>
              <li>• Add any must-have qualifications</li>
            </ul>
          </div>

          {/* Submit Button */}
          <div className="flex gap-3">
            <button
              type="submit"
              disabled={loading}
              className="flex-1 flex items-center justify-center gap-2 px-6 py-3 bg-primary-600 text-white font-medium rounded-lg hover:bg-primary-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <LoadingSpinner size="sm" />
                  Creating...
                </>
              ) : (
                <>
                  Continue
                  <FiArrowRight size={20} />
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </Layout>
  );
}
