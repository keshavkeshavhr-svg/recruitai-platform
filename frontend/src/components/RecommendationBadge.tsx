import { RecommendationType } from '@/types';
import { RECOMMENDATION_COLORS, RECOMMENDATION_LABELS } from '@/utils/constants';
import clsx from 'clsx';

interface RecommendationBadgeProps {
  recommendation: RecommendationType;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export default function RecommendationBadge({
  recommendation,
  size = 'md',
  className,
}: RecommendationBadgeProps) {
  const sizeClasses = {
    sm: 'px-2 py-1 text-xs',
    md: 'px-3 py-1.5 text-sm',
    lg: 'px-4 py-2 text-base',
  };

  return (
    <div
      className={clsx(
        'inline-flex items-center rounded-full border font-semibold',
        sizeClasses[size],
        RECOMMENDATION_COLORS[recommendation],
        className
      )}
    >
      {RECOMMENDATION_LABELS[recommendation]}
    </div>
  );
}
