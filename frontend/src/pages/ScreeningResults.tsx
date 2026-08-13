import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { FiEye, FiShare2, FiDownload, FiFilter } from 'react-icons/fi';
import toast from 'react-hot-toast';
import { useScreenings, useCandidates } from '@/hooks/useApi';
import { CandidateResult } from '@/types';
import { useAppStore } from '@/store';
import Layout from '@/components/Layout';
import LoadingSpinner from '@/components/LoadingSpinner';
import ScoreCard from '@/components/ScoreCard';
import RecommendationBadge from '@/components/RecommendationBadge';
import { formatDate, formatDuration } from '@/utils/helpers';

export default function ScreeningResults() {
  const { screeningId } = useParams<{ screeningId: string }>();
  const { data: screening, loading: screeningLoading, getScreening } = useScreenings();
  const { execute: executeCandidate } = useCandidates();
  const [candidates, setCandidates] = useState<CandidateResult[]>([]);
  const [filterMinScore, setFilterMinScore] = useState(0);

  const setSelectedCandidate = useAppStore((state) => state.setSelectedCandidate);

  useEffect(() => {
    if (screeningId) {
      getScreening(screeningId)
        .then((data) => {
          setCandidates(data.candidates_ranked || []);
        })
        .catch((err) => toast.error('Failed to load screening results'));
    }
  }, [screeningId, getScreening]);

  const filteredCandidates = candidates.filter((c) => c.overall_score >= filterMinScore);

  if (screeningLoading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-full">
          <LoadingSpinner message="Loading screening results..." />
        </div>
      </Layout>
    );
  }

  if (!screening) {
    return (
      <Layout>
        <div className="text-center py-12">
          <p className="text-gray-600 mb-4">Screening not found</p>
          <Link to="/screenings" className="text-primary-600 hover:underline">
            Back to screenings
          </Link>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-8">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">{screening.job_title}</h1>
          <p className="text-gray-600 mt-2">
            Created {formatDate(screening.created_at)} • Completed in {formatDuration(screening.processing_time_seconds)}
          </p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
            <p className="text-sm font-medium text-gray-600 mb-2">Total Candidates</p>
            <p className="text-3xl font-bold text-gray-900">{screening.total_candidates}</p>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
            <p className="text-sm font-medium text-gray-600 mb-2">Shortlisted</p>
            <p className="text-3xl font-bold text-success-600">{screening.shortlisted_count}</p>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
            <p className="text-sm font-medium text-gray-600 mb-2">Shortlist Rate</p>
            <p className="text-3xl font-bold text-primary-600">
              {((screening.shortlisted_count / screening.total_candidates) * 100).toFixed(1)}%
            </p>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
            <p className="text-sm font-medium text-gray-600 mb-2">Processing Time</p>
            <p className="text-3xl font-bold text-gray-900">{formatDuration(screening.processing_time_seconds)}</p>
          </div>
        </div>

        {/* Filter */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100 flex items-center gap-4">
          <FiFilter size={20} className="text-gray-600" />
          <div className="flex-1">
            <label htmlFor="minScore" className="text-sm font-medium text-gray-700 block mb-2">
              Minimum Score: {filterMinScore}
            </label>
            <input
              type="range"
              id="minScore"
              min="0"
              max="100"
              value={filterMinScore}
              onChange={(e) => setFilterMinScore(Number(e.target.value))}
              className="w-full"
            />
          </div>
          <span className="text-sm text-gray-600">
            {filteredCandidates.length} of {candidates.length} candidates
          </span>
        </div>

        {/* Candidates List */}
        <div className="bg-white rounded-lg shadow-md border border-gray-100 overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-100">
            <h2 className="text-lg font-bold text-gray-900">Ranked Candidates</h2>
          </div>

          {filteredCandidates.length === 0 ? (
            <div className="p-12 text-center">
              <p className="text-gray-600">No candidates match the current filter</p>
            </div>
          ) : (
            <div className="divide-y divide-gray-100">
              {filteredCandidates.map((candidate) => (
                <div
                  key={candidate.candidate_id}
                  className="px-6 py-4 hover:bg-gray-50 transition-all duration-200"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-3">
                        <div className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-primary-100 text-primary-700 font-bold">
                          #{candidate.rank}
                        </div>
                        <div>
                          <h3 className="font-semibold text-gray-900">{candidate.name || candidate.filename}</h3>
                          <p className="text-xs text-gray-500">{candidate.filename}</p>
                        </div>
                      </div>

                      {/* Scores */}
                      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-3">
                        <ScoreCard label="Overall" score={candidate.overall_score} size="sm" />
                        <ScoreCard label="Required Skills" score={candidate.component_scores.required_skill_score} size="sm" />
                        <ScoreCard label="Experience" score={candidate.component_scores.experience_score} size="sm" />
                        <ScoreCard label="Semantic Match" score={candidate.component_scores.semantic_score} size="sm" />
                      </div>

                      {/* Strengths & Gaps */}
                      <div className="grid grid-cols-2 gap-4 text-sm">
                        <div>
                          <p className="font-medium text-gray-700 mb-1">Strengths:</p>
                          <p className="text-gray-600">{candidate.strengths.slice(0, 2).join(', ')}</p>
                        </div>
                        <div>
                          <p className="font-medium text-gray-700 mb-1">Gaps:</p>
                          <p className="text-gray-600">{candidate.gaps.slice(0, 2).join(', ')}</p>
                        </div>
                      </div>
                    </div>

                    {/* Actions */}
                    <div className="flex flex-col items-end gap-3 ml-4">
                      <RecommendationBadge recommendation={candidate.recommendation} />
                      <p className="text-xs text-gray-500">Confidence: {(candidate.confidence * 100).toFixed(0)}%</p>
                      <Link
                        to={`/candidates/${candidate.candidate_id}`}
                        className="flex items-center gap-2 px-4 py-2 text-primary-600 hover:bg-primary-50 rounded-lg transition-all duration-200 font-medium"
                      >
                        <FiEye size={16} />
                        View Details
                      </Link>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}
