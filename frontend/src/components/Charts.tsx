import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from 'recharts';
import { ComponentScores, RecommendationType } from '@/types';
import { RECOMMENDATION_COLORS } from '@/utils/constants';

interface ScoreChartProps {
  scores: ComponentScores;
}

export function ScoreChart({ scores }: ScoreChartProps) {
  const data = [
    { name: 'Required Skills', value: scores.required_skill_score },
    { name: 'Semantic', value: scores.semantic_score },
    { name: 'Experience', value: scores.experience_score },
    { name: 'Projects', value: scores.project_score },
    { name: 'Education', value: scores.education_score },
    { name: 'Preferred Skills', value: scores.preferred_skill_score },
    { name: 'LLM Eval', value: scores.llm_score },
    { name: 'Confidence', value: scores.confidence_score },
  ];

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
        <YAxis />
        <Tooltip />
        <Bar dataKey="value" fill="#0ea5e9" />
      </BarChart>
    </ResponsiveContainer>
  );
}

interface RecommendationDistributionProps {
  data: Array<{
    recommendation: RecommendationType;
    count: number;
  }>;
}

export function RecommendationDistribution({ data }: RecommendationDistributionProps) {
  const colors = [
    '#22c55e', // STRONG_ACCEPT
    '#84cc16', // ACCEPT
    '#f59e0b', // MAYBE
    '#ef4444', // REJECT
    '#dc2626', // STRONG_REJECT
  ];

  const chartData = data.map((item) => ({
    name: item.recommendation.replace(/_/g, ' ').toUpperCase(),
    value: item.count,
  }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <PieChart>
        <Pie
          data={chartData}
          cx="50%"
          cy="50%"
          labelLine={false}
          label={({ name, value }) => `${name}: ${value}`}
          outerRadius={80}
          fill="#8884d8"
          dataKey="value"
        >
          {chartData.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
          ))}
        </Pie>
        <Tooltip />
      </PieChart>
    </ResponsiveContainer>
  );
}

interface RadarChartProps {
  data: ComponentScores;
  name?: string;
}

export function ScoreRadarChart({ data, name = 'Candidate' }: RadarChartProps) {
  const chartData = [
    { subject: 'Required Skills', A: data.required_skill_score },
    { subject: 'Semantic', A: data.semantic_score },
    { subject: 'Experience', A: data.experience_score },
    { subject: 'Projects', A: data.project_score },
    { subject: 'Education', A: data.education_score },
    { subject: 'Preferred Skills', A: data.preferred_skill_score },
    { subject: 'LLM Eval', A: data.llm_score },
  ];

  return (
    <ResponsiveContainer width="100%" height={400}>
      <RadarChart data={chartData}>
        <PolarGrid />
        <PolarAngleAxis dataKey="subject" />
        <PolarRadiusAxis />
        <Radar name={name} dataKey="A" stroke="#0ea5e9" fill="#0ea5e9" fillOpacity={0.6} />
        <Tooltip />
        <Legend />
      </RadarChart>
    </ResponsiveContainer>
  );
}

interface SkillDistributionProps {
  matched: number;
  partial: number;
  missing: number;
}

export function SkillDistribution({ matched, partial, missing }: SkillDistributionProps) {
  const data = [
    { name: 'Matched', value: matched, fill: '#22c55e' },
    { name: 'Partial', value: partial, fill: '#f59e0b' },
    { name: 'Missing', value: missing, fill: '#ef4444' },
  ];

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart
        data={data}
        layout="vertical"
        margin={{ top: 5, right: 30, left: 100, bottom: 5 }}
      >
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis type="number" />
        <YAxis dataKey="name" type="category" />
        <Tooltip />
        <Bar dataKey="value" fill="#0ea5e9">
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={entry.fill} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
