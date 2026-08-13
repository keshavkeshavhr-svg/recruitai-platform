import { RecommendationType } from '@/types';

export const RECOMMENDATION_COLORS: Record<RecommendationType, string> = {
  [RecommendationType.STRONG_SHORTLIST]: 'bg-success-100 text-success-800 border-success-300',
  [RecommendationType.SHORTLIST]: 'bg-success-50 text-success-700 border-success-200',
  [RecommendationType.MAYBE]: 'bg-warning-50 text-warning-700 border-warning-200',
  [RecommendationType.REJECT]: 'bg-danger-50 text-danger-700 border-danger-200',
};

export const RECOMMENDATION_LABELS: Record<RecommendationType, string> = {
  [RecommendationType.STRONG_SHORTLIST]: 'Strong Shortlist',
  [RecommendationType.SHORTLIST]: 'Shortlist',
  [RecommendationType.MAYBE]: 'Maybe',
  [RecommendationType.REJECT]: 'Reject',
};

export const SCORE_RANGES = {
  EXCELLENT: { min: 80, label: 'Excellent' },
  GOOD: { min: 60, label: 'Good' },
  FAIR: { min: 40, label: 'Fair' },
  POOR: { min: 0, label: 'Poor' },
};

export const SKILL_MATCH_ICONS = {
  matched: '✓',
  partial: '◐',
  missing: '✗',
};

export const FILE_UPLOAD_LIMITS = {
  MAX_SIZE_MB: 10,
  MAX_FILES: 50,
  ALLOWED_TYPES: ['.pdf', '.docx', '.doc'],
};
