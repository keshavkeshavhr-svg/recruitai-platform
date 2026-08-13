// Screening Types
export interface JobRequirements {
  job_title: string;
  required_skills: string[];
  preferred_skills: string[];
  years_of_experience: number;
  key_responsibilities: string[];
}

export interface ScreeningRequest {
  job_description: string;
  screening_name: string;
  weights?: ScoringWeights;
}

export interface ScreeningResponse {
  screening_id: string;
  status: ScreeningStatus;
  job_requirements: JobRequirements;
  created_at: string;
}

export interface ScreeningResults {
  screening_id: string;
  job_title: string;
  total_candidates: number;
  shortlisted_count: number;
  candidates_ranked: CandidateResult[];
  processing_time_seconds: number;
  created_at: string;
  completed_at: string;
}

export enum ScreeningStatus {
  CREATED = 'created',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed',
}

// Candidate Types
export interface CandidateResult {
  rank: number;
  candidate_id: string;
  name: string;
  filename: string;
  overall_score: number;
  confidence: number;
  recommendation: RecommendationType;
  strengths: string[];
  gaps: string[];
  component_scores: ComponentScores;
}

export interface DetailedCandidateResult extends CandidateResult {
  profile: CandidateProfile;
  skill_matches: SkillMatch[];
  explanation: string;
  evidence_map: Record<string, Evidence[]>;
  llm_evaluation?: LLMEvaluation;
  partial_matches: string[];
}

export interface CandidateProfile {
  candidate_id: string;
  name?: string;
  email?: string;
  phone?: string;
  skills: string[];
  experience: Experience[];
  total_experience_years: number;
  projects: Project[];
  education: Education[];
  certifications: string[];
  summary?: string;
  technologies: string[];
  resume_text: string;
  filename: string;
}

export interface SkillMatch {
  skill: string;
  level: SkillMatchLevel;
  evidence_count: number;
  confidence: number;
}

export enum SkillMatchLevel {
  MATCHED = 'matched',
  PARTIAL = 'partial',
  MISSING = 'missing',
}

export interface Evidence {
  text: string;
  source: string;
  confidence: number;
  page?: number;
}

export interface LLMEvaluation {
  assessment: string;
  strengths: string[];
  concerns: string[];
  reasoning: string;
  confidence: number;
}

export interface ComponentScores {
  required_skill_score: number;
  semantic_score: number;
  experience_score: number;
  project_score: number;
  education_score: number;
  preferred_skill_score: number;
  llm_score: number;
  confidence_score: number;
}

export enum RecommendationType {
  STRONG_SHORTLIST = 'STRONG_SHORTLIST',
  SHORTLIST = 'SHORTLIST',
  MAYBE = 'MAYBE',
  REJECT = 'REJECT',
}

export interface ScoringWeights {
  required_skill_weight: number;
  semantic_weight: number;
  experience_weight: number;
  project_weight: number;
  education_weight: number;
  preferred_skill_weight: number;
  llm_weight: number;
  confidence_weight: number;
}

export interface UploadResponse {
  screening_id: string;
  uploaded_count: number;
  candidate_ids: string[];
}

export interface ComparisonRequest {
  screening_id: string;
  candidate_ids: string[];
}

export interface ComparisonResult {
  screening_id: string;
  candidates: DetailedCandidateResult[];
  comparison_matrix: Record<string, number[]>;
  winner_analysis: string;
}

// Education, Experience & Projects
export interface Experience {
  title: string;
  company: string;
  duration: string;
  years: number;
  description: string;
  technologies: string[];
}

export interface Education {
  degree: string;
  field_of_study: string;
  institution: string;
  graduation_year?: number;
}

export interface Project {
  name: string;
  description: string;
  technologies: string[];
  duration?: string;
}

// API Error
export interface ApiError {
  error: string;
  message: string;
  details?: string;
}
