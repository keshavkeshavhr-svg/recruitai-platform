import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { FiArrowRight, FiArrowLeft } from 'react-icons/fi';
import toast from 'react-hot-toast';
import { useScreenings } from '@/hooks/useApi';
import Layout from '@/components/Layout';
import FileUpload from '@/components/FileUpload';
import LoadingSpinner from '@/components/LoadingSpinner';

export default function UploadResumes() {
  const { screeningId } = useParams<{ screeningId: string }>();
  const navigate = useNavigate();
  const { execute, loading } = useScreenings();
  const [files, setFiles] = useState<File[]>([]);

  const handleFilesSelected = (selectedFiles: File[]) => {
    setFiles(selectedFiles);
  };

  const handleAnalyze = async () => {
    if (files.length === 0) {
      toast.error('Please select at least one resume');
      return;
    }

    try {
      await execute(
        fetch(`/api/screenings/${screeningId}/analyze`, {
          method: 'POST',
          body: (() => {
            const formData = new FormData();
            files.forEach((file) => {
              formData.append('files', file);
            });
            return formData;
          })(),
        }).then(r => r.json())
      );

      toast.success('Analysis complete! Redirecting to results...');
      setTimeout(() => {
        navigate(`/screenings/${screeningId}`);
      }, 1000);
    } catch (err: any) {
      toast.error(err.message || 'Failed to analyze resumes');
    }
  };

  return (
    <Layout>
      <div className="max-w-3xl">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Upload Resumes</h1>
          <p className="text-gray-600 mt-2">
            Upload candidate resumes for analysis. Supported formats: PDF, DOC, DOCX
          </p>
        </div>

        {/* File Upload */}
        <div className="bg-white rounded-lg shadow-md p-8 border border-gray-100 mb-8">
          <FileUpload onFilesSelected={handleFilesSelected} />
        </div>

        {/* Analysis Info */}
        <div className="bg-primary-50 border border-primary-200 rounded-lg p-4 mb-8">
          <h3 className="font-medium text-primary-900 mb-2">What happens next:</h3>
          <ul className="text-sm text-primary-800 space-y-1">
            <li>• Resumes will be parsed and analyzed</li>
            <li>• AI agents will evaluate candidate skills and experience</li>
            <li>• Vector search will find relevant evidence</li>
            <li>• Candidates will be ranked based on job match</li>
            <li>• Comprehensive reports will be generated</li>
          </ul>
        </div>

        {/* Buttons */}
        <div className="flex gap-3">
          <button
            onClick={() => navigate(-1)}
            className="flex items-center justify-center gap-2 px-6 py-3 border border-gray-300 text-gray-900 font-medium rounded-lg hover:bg-gray-50 transition-all duration-200"
          >
            <FiArrowLeft size={20} />
            Back
          </button>
          <button
            onClick={handleAnalyze}
            disabled={loading || files.length === 0}
            className="flex-1 flex items-center justify-center gap-2 px-6 py-3 bg-primary-600 text-white font-medium rounded-lg hover:bg-primary-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <LoadingSpinner size="sm" />
                Analyzing {files.length} resume{files.length !== 1 ? 's' : ''}...
              </>
            ) : (
              <>
                Start Analysis
                <FiArrowRight size={20} />
              </>
            )}
          </button>
        </div>
      </div>
    </Layout>
  );
}
