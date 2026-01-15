// Shared types for My Personal Agents

export interface Execution {
  id: string;
  agent_type: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  input_data: Record<string, any>;
  output_data?: Record<string, any>;
  error_message?: string;
  progress?: number;
  created_at: string;
  started_at?: string;
  completed_at?: string;
}

export interface ExecutionCreate {
  agent_type: string;
  input_data: Record<string, any>;
}

export interface Candidate {
  id: string;
  name: string;
  email: string;
  phone?: string;
  location?: string;
  linkedin_url?: string;
  github_url?: string;
  portfolio_url?: string;
  summary?: string;
  skills: string[];
  experience_count: number;
  education_count: number;
  project_count: number;
  created_at: string;
  updated_at: string;
}

export interface ResumeContent {
  contact: {
    name: string;
    email: string;
    phone?: string;
    location?: string;
    linkedin?: string;
    github?: string;
  };
  summary: string;
  skills: string[];
  experience: Array<{
    company: string;
    position: string;
    location?: string;
    dates: string;
    achievements: string[];
  }>;
  education: Array<{
    institution: string;
    degree: string;
    location?: string;
    dates: string;
  }>;
  projects: Array<{
    name: string;
    technologies: string[];
    description: string;
    achievements: string[];
  }>;
}

export interface JobAnalysis {
  title: string;
  required_skills: string[];
  experience_level: string;
  keywords: string[];
  summary: string;
}

export interface ResumeJudgeResult {
  score: number;
  feedback: string;
  strengths: string[];
  weaknesses: string[];
  recommendations: string[];
  ats_score: number;
  keyword_match: number;
}