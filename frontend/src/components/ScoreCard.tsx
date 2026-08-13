import { formatScore, getScoreColor, getProgressBarColor } from '@/utils/helpers';
import clsx from 'clsx';

interface ScoreCardProps {
  label: string;
  score: number;
  maxScore?: number;
  size?: 'sm' | 'md' | 'lg';
  showBar?: boolean;
  showLabel?: boolean;
}

export default function ScoreCard({
  label,
  score,
  maxScore = 100,
  size = 'md',
  showBar = true,
  showLabel = true,
}: ScoreCardProps) {
  const percentage = (score / maxScore) * 100;
  const scoreColor = getScoreColor(score);
  const barColor = getProgressBarColor(score);

  const sizeClasses = {
    sm: { container: 'p-3', text: 'text-sm' },
    md: { container: 'p-4', text: 'text-base' },
    lg: { container: 'p-6', text: 'text-lg' },
  };

  return (
    <div className={`${sizeClasses[size].container}`}>
      <div className="flex items-center justify-between mb-2">
        <span className={`${sizeClasses[size].text} font-medium text-gray-700`}>{label}</span>
        <span className={`${sizeClasses[size].text} font-bold ${scoreColor}`}>
          {formatScore(score)}/{maxScore}
        </span>
      </div>

      {showBar && (
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div
            className={`${barColor} h-2 rounded-full transition-all duration-300`}
            style={{ width: `${Math.min(percentage, 100)}%` }}
          />
        </div>
      )}

      {showLabel && (
        <p className="text-xs text-gray-500 mt-2">
          {percentage.toFixed(0)}% Match
        </p>
      )}
    </div>
  );
}
