import clsx from 'clsx';

interface CircularProgressProps {
  percentage: number;
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
  strokeWidth?: number;
}

export function CircularProgress({
  percentage,
  size = 'md',
  showLabel = true,
  strokeWidth = 4,
}: CircularProgressProps) {
  const sizeMap = { sm: 60, md: 100, lg: 150 };
  const dimension = sizeMap[size];
  const radius = (dimension - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const offset = circumference - (percentage / 100) * circumference;

  const getColor = (pct: number) => {
    if (pct >= 80) return '#22c55e';
    if (pct >= 60) return '#0ea5e9';
    if (pct >= 40) return '#f59e0b';
    return '#ef4444';
  };

  return (
    <div className="flex items-center justify-center">
      <div style={{ position: 'relative', width: dimension, height: dimension }}>
        <svg width={dimension} height={dimension} style={{ transform: 'rotate(-90deg)' }}>
          <circle
            cx={dimension / 2}
            cy={dimension / 2}
            r={radius}
            fill="none"
            stroke="#e5e7eb"
            strokeWidth={strokeWidth}
          />
          <circle
            cx={dimension / 2}
            cy={dimension / 2}
            r={radius}
            fill="none"
            stroke={getColor(percentage)}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            style={{ transition: 'stroke-dashoffset 0.5s ease' }}
          />
        </svg>
        {showLabel && (
          <div
            style={{
              position: 'absolute',
              top: '50%',
              left: '50%',
              transform: 'translate(-50%, -50%)',
              textAlign: 'center',
            }}
          >
            <div style={{ fontSize: size === 'sm' ? '16px' : size === 'md' ? '24px' : '32px', fontWeight: 'bold' }}>
              {Math.round(percentage)}%
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

interface LinearProgressProps {
  percentage: number;
  label?: string;
  showLabel?: boolean;
  animated?: boolean;
}

export function LinearProgress({
  percentage,
  label,
  showLabel = true,
  animated = true,
}: LinearProgressProps) {
  const getColor = (pct: number) => {
    if (pct >= 80) return 'bg-success-500';
    if (pct >= 60) return 'bg-primary-500';
    if (pct >= 40) return 'bg-warning-500';
    return 'bg-danger-500';
  };

  return (
    <div>
      {(label || showLabel) && (
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium text-gray-700">{label}</span>
          <span className="text-sm font-semibold text-gray-900">{Math.round(percentage)}%</span>
        </div>
      )}
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div
          className={clsx(
            'h-2 rounded-full transition-all duration-500',
            getColor(percentage),
            animated && 'animate-pulse'
          )}
          style={{ width: `${Math.min(percentage, 100)}%` }}
        />
      </div>
    </div>
  );
}

interface StepProgressProps {
  steps: Array<{
    label: string;
    completed: boolean;
    active?: boolean;
  }>;
}

export function StepProgress({ steps }: StepProgressProps) {
  return (
    <div>
      <div className="flex items-center">
        {steps.map((step, index) => (
          <div key={index} className="flex items-center flex-1">
            {/* Circle */}
            <div
              className={clsx(
                'flex items-center justify-center w-8 h-8 rounded-full border-2 font-semibold text-sm transition-all duration-200',
                step.completed
                  ? 'bg-success-500 text-white border-success-500'
                  : step.active
                    ? 'bg-primary-500 text-white border-primary-500'
                    : 'bg-white text-gray-400 border-gray-300'
              )}
            >
              {step.completed ? '✓' : index + 1}
            </div>

            {/* Line */}
            {index < steps.length - 1 && (
              <div
                className={clsx(
                  'flex-1 h-1 mx-2',
                  step.completed ? 'bg-success-500' : 'bg-gray-300'
                )}
              />
            )}
          </div>
        ))}
      </div>

      {/* Labels */}
      <div className="flex mt-2 gap-4">
        {steps.map((step, index) => (
          <div key={index} className="flex-1">
            <p className="text-xs font-medium text-gray-700">{step.label}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
