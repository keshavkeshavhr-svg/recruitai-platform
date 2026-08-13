import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { FiArrowLeft, FiX } from 'react-icons/fi';
import toast from 'react-hot-toast';
import { useCandidates } from '@/hooks/useApi';
import { DetailedCandidateResult } from '@/types';
import Layout from '@/components/Layout';
import LoadingSpinner from '@/components/LoadingSpinner';
import RecommendationBadge from '@/components/RecommendationBadge';
import ScoreCard from '@/components/ScoreCard';
import { formatScore } from '@/utils/helpers';

export default function ComparisonView() {
  const { screeningId } = useParams<{ screeningId: string }>();
  const [candidateIds, setCandidateIds] = useState<string[]>([]);
  const [candidates, setCandidates] = useState<DetailedCandidateResult[]>([]);
  const [loading, setLoading] = useState(false);
  const { execute } = useCandidates();

  const handleAddCandidate = () => {
    // In a real app, this would open a modal to select candidates
    toast.info('Select candidates from the results page');
  };

  const handleRemoveCandidate = (id: string) => {
    const newIds = candidateIds.filter((cid) => cid !== id);
    setCandidateIds(newIds);
    setCandidates(candidates.filter((c) => c.candidate_id !== id));
  };

  if (candidates.length === 0) {
    return (
      <Layout>
        <div className="max-w-4xl mx-auto">
          <Link
            to={`/screenings/${screeningId}`}
            className="inline-flex items-center gap-2 text-primary-600 hover:text-primary-700 mb-4"
          >
            <FiArrowLeft size={16} />
            Back to Screening
          </Link>

          <div className="bg-white rounded-lg shadow-md border border-gray-100 p-12 text-center">
            <p className="text-gray-600 mb-4">No candidates selected for comparison</p>
            <button
              onClick={handleAddCandidate}
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-all duration-200"
            >
              Add Candidates to Compare
            </button>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-8">
        {/* Header */}
        <div>
          <Link
            to={`/screenings/${screeningId}`}
            className="inline-flex items-center gap-2 text-primary-600 hover:text-primary-700 mb-4"
          >
            <FiArrowLeft size={16} />
            Back to Screening
          </Link>
          <h1 className="text-3xl font-bold text-gray-900">Candidate Comparison</h1>
          <p className="text-gray-600 mt-2">
            Comparing {candidates.length} candidate{candidates.length !== 1 ? 's' : ''}
          </p>
        </div>

        {/* Comparison Table */}
        <div className="bg-white rounded-lg shadow-md border border-gray-100 overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="px-6 py-4 text-left text-sm font-semibold text-gray-900 bg-gray-50 sticky left-0">
                  Metric
                </th>
                {candidates.map((candidate) => (
                  <th
                    key={candidate.candidate_id}
                    className="px-6 py-4 text-center min-w-48 bg-gray-50"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div className="text-left flex-1">
                        <p className="font-semibold text-gray-900">{candidate.name}</p>
                        <p className="text-xs text-gray-500">{candidate.filename}</p>
                      </div>
                      <button
                        onClick={() => handleRemoveCandidate(candidate.candidate_id)}
                        className="p-1 hover:bg-gray-200 rounded transition-all duration-200"
                      >
                        <FiX size={16} className="text-gray-600" />
                      </button>
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {/* Overall Score */}
              <tr className="hover:bg-gray-50">
                <td className="px-6 py-4 font-semibold text-gray-900 bg-gray-50 sticky left-0">
                  Overall Score
                </td>
                {candidates.map((candidate) => (
                  <td
                    key={candidate.candidate_id}
                    className="px-6 py-4 text-center"
                  >
                    <div className="text-2xl font-bold text-primary-600">
                      {formatScore(candidate.overall_score)}
                    </div>
                    <RecommendationBadge recommendation={candidate.recommendation} size="sm" />
                  </td>
                ))}
              </tr>

              {/* Component Scores */}
              {[
                { key: 'required_skill_score', label: 'Required Skills' },
                { key: 'semantic_score', label: 'Semantic Match' },
                { key: 'experience_score', label: 'Experience' },
                { key: 'project_score', label: 'Projects' },
                { key: 'education_score', label: 'Education' },
                { key: 'preferred_skill_score', label: 'Preferred Skills' },
                { key: 'llm_score', label: 'LLM Evaluation' },
                { key: 'confidence_score', label: 'Confidence' },
              ].map((metric) => (
                <tr key={metric.key} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm font-medium text-gray-700 bg-gray-50 sticky left-0">
                    {metric.label}
                  </td>
                  {candidates.map((candidate) => {
                    const score = (candidate.component_scores as any)[metric.key];
                    const bgColor = score >= 80 ? 'bg-success-50' : score >= 60 ? 'bg-primary-50' : score >= 40 ? 'bg-warning-50' : 'bg-danger-50';
                    return (
                      <td
                        key={candidate.candidate_id}
                        className={`px-6 py-4 text-center font-semibold ${bgColor}`}
                      >
                        {formatScore(score)}
                      </td>
                    );
                  })}
                </tr>
              ))}

              {/* Strengths Count */}
              <tr className="hover:bg-gray-50">
                <td className="px-6 py-4 text-sm font-medium text-gray-700 bg-gray-50 sticky left-0">
                  Key Strengths
                </td>
                {candidates.map((candidate) => (
                  <td
                    key={candidate.candidate_id}
                    className="px-6 py-4"
                  >
                    <ul className="text-sm text-gray-700 space-y-1">
                      {candidate.strengths.slice(0, 3).map((strength, idx) => (
                        <li key={idx}>• {strength}</li>
                      ))}
                    </ul>
                  </td>
                ))}
              </tr>

              {/* Gaps Count */}
              <tr className="hover:bg-gray-50">
                <td className="px-6 py-4 text-sm font-medium text-gray-700 bg-gray-50 sticky left-0">
                  Concerns & Gaps
                </td>
                {candidates.map((candidate) => (
                  <td
                    key={candidate.candidate_id}
                    className="px-6 py-4"
                  >
                    <ul className="text-sm text-gray-700 space-y-1">
                      {candidate.gaps.slice(0, 3).map((gap, idx) => (
                        <li key={idx}>• {gap}</li>
                      ))}
                    </ul>
                  </td>
                ))}
              </tr>

              {/* Confidence */}
              <tr className="hover:bg-gray-50">
                <td className="px-6 py-4 text-sm font-medium text-gray-700 bg-gray-50 sticky left-0">
                  Confidence
                </td>
                {candidates.map((candidate) => (
                  <td
                    key={candidate.candidate_id}
                    className="px-6 py-4 text-center font-semibold text-gray-900"
                  >
                    {(candidate.confidence * 100).toFixed(0)}%
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>

        {/* Winner Analysis */}
        {candidates.length > 0 && (
          <div className="bg-success-50 border border-success-200 rounded-lg p-6">
            <h2 className="font-semibold text-success-900 mb-2">Recommendation</h2>
            <p className="text-success-800">
              Based on the comparison, <strong>{candidates.sort((a, b) => b.overall_score - a.overall_score)[0].name}</strong> is the strongest candidate with a score of{' '}
              <strong>{formatScore(candidates.sort((a, b) => b.overall_score - a.overall_score)[0].overall_score)}/100</strong>.
            </p>
          </div>
        )}

        {/* Button to Add More */}
        <button
          onClick={handleAddCandidate}
          className="w-full px-6 py-3 border-2 border-dashed border-primary-300 text-primary-600 font-medium rounded-lg hover:border-primary-400 transition-all duration-200"
        >
          Add Another Candidate to Compare
        </button>
      </div>
    </Layout>
  );
}
