import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  FiArrowLeft,
  FiMail,
  FiPhone,
  FiMapPin,
  FiBriefcase,
  FiAward,
  FiCode,
  FiCheckCircle,
  FiAlertCircle,
} from 'react-icons/fi';
import toast from 'react-hot-toast';
import { useCandidates } from '@/hooks/useApi';
import { DetailedCandidateResult, SkillMatchLevel } from '@/types';
import Layout from '@/components/Layout';
import LoadingSpinner from '@/components/LoadingSpinner';
import ScoreCard from '@/components/ScoreCard';
import RecommendationBadge from '@/components/RecommendationBadge';
import { formatScore } from '@/utils/helpers';
import { SKILL_MATCH_ICONS } from '@/utils/constants';

export default function CandidateDetail() {
  const { candidateId } = useParams<{ candidateId: string }>();
  const [candidateData, setCandidateData] = useState<DetailedCandidateResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (candidateId) {
      setLoading(true);
      setError(null);
      
      fetch(`/api/candidates/${candidateId}`)
        .then((response) => {
          if (!response.ok) {
            throw new Error(`Failed to fetch candidate: ${response.status}`);
          }
          return response.json();
        })
        .then((data) => {
          console.log('Candidate data received:', data);
          setCandidateData(data);
          setLoading(false);
        })
        .catch((err) => {
          console.error('Failed to load candidate:', err);
          setError(err.message);
          setLoading(false);
          toast.error('Failed to load candidate details');
        });
    }
  }, [candidateId]);

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-full">
          <LoadingSpinner message="Loading candidate details..." />
        </div>
      </Layout>
    );
  }

  if (error || !candidateData) {
    return (
      <Layout>
        <div className="text-center py-12">
          <p className="text-gray-600 mb-4">Candidate not found</p>
          {error && <p className="text-sm text-red-600 mb-4">{error}</p>}
          <Link to="/" className="text-primary-600 hover:underline">
            Back to dashboard
          </Link>
        </div>
      </Layout>
    );
  }

  const { profile, skill_matches, component_scores, explanation, evidence_map } = candidateData;

  return (
    <Layout>
      <div className="space-y-8">
        {/* Header */}
        <div className="flex items-start justify-between">
          <div>
            <Link
              to="/"
              className="inline-flex items-center gap-2 text-primary-600 hover:text-primary-700 mb-4"
            >
              <FiArrowLeft size={16} />
              Back
            </Link>
            <h1 className="text-3xl font-bold text-gray-900">{profile.name || 'Anonymous Candidate'}</h1>
            <p className="text-gray-600 mt-1">{profile.experience[0]?.title || 'Candidate'}</p>
          </div>
          <div className="text-right">
            <p className="text-4xl font-bold text-primary-600 mb-2">
              {formatScore(candidateData.overall_score)}
            </p>
            <RecommendationBadge recommendation={candidateData.recommendation} size="lg" />
            <p className="text-xs text-gray-500 mt-2">
              Confidence: {(candidateData.confidence * 100).toFixed(0)}%
            </p>
          </div>
        </div>

        {/* Contact Info */}
        {(profile.email || profile.phone) && (
          <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
            <h2 className="font-semibold text-gray-900 mb-4">Contact Information</h2>
            <div className="space-y-3">
              {profile.email && (
                <div className="flex items-center gap-3">
                  <FiMail className="text-gray-600" size={20} />
                  <span className="text-gray-700">{profile.email}</span>
                </div>
              )}
              {profile.phone && (
                <div className="flex items-center gap-3">
                  <FiPhone className="text-gray-600" size={20} />
                  <span className="text-gray-700">{profile.phone}</span>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Component Scores */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
          <h2 className="font-semibold text-gray-900 mb-4">Score Breakdown</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <ScoreCard label="Required Skills" score={component_scores.required_skill_score} />
            <ScoreCard label="Semantic Match" score={component_scores.semantic_score} />
            <ScoreCard label="Experience" score={component_scores.experience_score} />
            <ScoreCard label="Projects" score={component_scores.project_score} />
            <ScoreCard label="Education" score={component_scores.education_score} />
            <ScoreCard label="Preferred Skills" score={component_scores.preferred_skill_score} />
            <ScoreCard label="LLM Evaluation" score={component_scores.llm_score} />
            <ScoreCard label="Confidence" score={component_scores.confidence_score} />
          </div>
        </div>

        {/* Skills */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
          <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <FiCode size={20} />
            Skills Assessment ({skill_matches.length})
          </h2>
          <div className="space-y-3">
            {skill_matches.map((skill) => (
              <div key={skill.skill} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center gap-3">
                  <span
                    className={`text-lg font-bold ${
                      skill.level === SkillMatchLevel.MATCHED
                        ? 'text-success-600'
                        : skill.level === SkillMatchLevel.PARTIAL
                          ? 'text-warning-600'
                          : 'text-danger-600'
                    }`}
                  >
                    {SKILL_MATCH_ICONS[skill.level as SkillMatchLevel]}
                  </span>
                  <div>
                    <p className="font-medium text-gray-900">{skill.skill}</p>
                    <p className="text-xs text-gray-600">{skill.evidence_count} evidence found</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm font-semibold text-gray-900">{(skill.confidence * 100).toFixed(0)}%</p>
                  <p className="text-xs text-gray-600 capitalize">{skill.level}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Experience */}
        {profile.total_experience_years > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
            <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <FiBriefcase size={20} />
              Experience
            </h2>
            <p className="text-lg font-semibold text-gray-900 mb-4">
              {profile.total_experience_years} years of experience
            </p>
            {profile.experience.length > 0 && (
              <div className="space-y-4">
                {profile.experience.map((exp, idx) => (
                  <div key={idx} className="border-l-2 border-primary-200 pl-4">
                    <h3 className="font-medium text-gray-900">{exp.title}</h3>
                    <p className="text-sm text-gray-700">{exp.company}</p>
                    <p className="text-xs text-gray-500">{exp.duration}</p>
                    <p className="text-sm text-gray-600 mt-2">{exp.description}</p>
                    {exp.technologies.length > 0 && (
                      <div className="flex flex-wrap gap-2 mt-2">
                        {exp.technologies.map((tech, techIdx) => (
                          <span key={techIdx} className="px-2 py-1 bg-primary-50 text-primary-700 text-xs rounded">
                            {tech}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Education */}
        {profile.education.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
            <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <FiAward size={20} />
              Education
            </h2>
            <div className="space-y-3">
              {profile.education.map((edu, idx) => (
                <div key={idx} className="pb-3 border-b border-gray-100 last:border-0">
                  <p className="font-medium text-gray-900">{edu.degree}</p>
                  <p className="text-sm text-gray-700">{edu.field_of_study}</p>
                  <p className="text-xs text-gray-500">{edu.institution}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Strengths & Gaps */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-success-50 rounded-lg border border-success-200 p-6">
            <h3 className="font-semibold text-success-900 mb-4 flex items-center gap-2">
              <FiCheckCircle size={20} />
              Strengths
            </h3>
            <ul className="space-y-2">
              {candidateData.strengths.map((strength, idx) => (
                <li key={idx} className="text-sm text-success-900 flex items-start gap-2">
                  <span className="text-success-600 font-bold">•</span>
                  {strength}
                </li>
              ))}
            </ul>
          </div>

          <div className="bg-warning-50 rounded-lg border border-warning-200 p-6">
            <h3 className="font-semibold text-warning-900 mb-4 flex items-center gap-2">
              <FiAlertCircle size={20} />
              Gaps & Concerns
            </h3>
            <ul className="space-y-2">
              {candidateData.gaps.map((gap, idx) => (
                <li key={idx} className="text-sm text-warning-900 flex items-start gap-2">
                  <span className="text-warning-600 font-bold">•</span>
                  {gap}
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Explanation */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
          <h2 className="font-semibold text-gray-900 mb-4">AI Evaluation</h2>
          <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">{explanation}</p>
        </div>

        {/* Evidence */}
        {Object.keys(evidence_map).length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
            <h2 className="font-semibold text-gray-900 mb-4">Supporting Evidence</h2>
            <div className="space-y-6">
              {Object.entries(evidence_map).map(([requirement, evidences]) => (
                <div key={requirement}>
                  <h3 className="text-sm font-semibold text-gray-900 mb-2">{requirement}</h3>
                  <div className="space-y-2">
                    {evidences.map((evidence, idx) => (
                      <div key={idx} className="p-3 bg-gray-50 rounded-lg border border-gray-200">
                        <p className="text-sm text-gray-700">{evidence.text}</p>
                        <div className="flex items-center justify-between mt-2">
                          <p className="text-xs text-gray-500">{evidence.source}</p>
                          <p className="text-xs font-medium text-primary-600">
                            {(evidence.confidence * 100).toFixed(0)}% confidence
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
