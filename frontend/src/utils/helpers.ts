import { SCORE_RANGES } from './constants';

export const formatScore = (score: number): string => {
  return `${score.toFixed(1)}`;
};

export const getScoreLabel = (score: number): string => {
  if (score >= SCORE_RANGES.EXCELLENT.min) return SCORE_RANGES.EXCELLENT.label;
  if (score >= SCORE_RANGES.GOOD.min) return SCORE_RANGES.GOOD.label;
  if (score >= SCORE_RANGES.FAIR.min) return SCORE_RANGES.FAIR.label;
  return SCORE_RANGES.POOR.label;
};

export const getScoreColor = (score: number): string => {
  if (score >= 80) return 'text-success-600';
  if (score >= 60) return 'text-primary-600';
  if (score >= 40) return 'text-warning-600';
  return 'text-danger-600';
};

export const getProgressBarColor = (score: number): string => {
  if (score >= 80) return 'bg-success-500';
  if (score >= 60) return 'bg-primary-500';
  if (score >= 40) return 'bg-warning-500';
  return 'bg-danger-500';
};

export const formatDate = (date: string | Date): string => {
  const d = typeof date === 'string' ? new Date(date) : date;
  return d.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
};

export const formatDateTime = (date: string | Date): string => {
  const d = typeof date === 'string' ? new Date(date) : date;
  return d.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
};

export const formatDuration = (seconds: number): string => {
  if (seconds < 60) return `${Math.round(seconds)}s`;
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = Math.round(seconds % 60);
  return `${minutes}m ${remainingSeconds}s`;
};

export const truncateText = (text: string, length: number): string => {
  if (text.length <= length) return text;
  return text.substring(0, length) + '...';
};

export const capitalizeFirstLetter = (text: string): string => {
  return text.charAt(0).toUpperCase() + text.slice(1);
};

export const formatArrayToString = (arr: string[], limit = 3): string => {
  if (arr.length <= limit) {
    return arr.join(', ');
  }
  return arr.slice(0, limit).join(', ') + `, +${arr.length - limit}`;
};

export const bytesToMB = (bytes: number): number => {
  return parseFloat((bytes / (1024 * 1024)).toFixed(2));
};

export const getMimeType = (filename: string): string => {
  const ext = filename.split('.').pop()?.toLowerCase();
  const mimeTypes: Record<string, string> = {
    pdf: 'application/pdf',
    docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    doc: 'application/msword',
  };
  return mimeTypes[ext || ''] || 'application/octet-stream';
};
