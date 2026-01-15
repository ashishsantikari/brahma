import axios from 'axios';

// API Configuration
export const API_BASE_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

// Create axios instance with default configuration
export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error: any) => {
    console.error('API Error:', error);
    
    // Handle network errors
    if (!error.response) {
      throw new Error('Network error - please check your connection');
    }
    
    // Handle API errors
    const message = error.response?.data?.detail || error.message || 'Unknown error occurred';
    throw new Error(message);
  }
);

// Types for API requests and responses
export interface ExecutionCreate {
  agent_type: string;
  input_data: Record<string, any>;
}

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

export interface CandidateCreate {
  name: string;
  email: string;
  phone?: string;
  location?: string;
  linkedin_url?: string;
  github_url?: string;
  portfolio_url?: string;
  summary?: string;
  skills: string[];
}

export interface HealthStatus {
  status: string;
  available_providers: string[];
  models: Record<string, any>;
  summary: {
    total_models: number;
    loaded_models: number;
    healthy_models: number;
    unhealthy_models: number;
  };
  recommendations: string[];
  lmstudio_status: string;
  server_details: {
    base_url: string;
    openai_compatible: boolean;
    rest_api_available: boolean;
  };
}

export interface ModelTestResult {
  success: boolean;
  model_id: string;
  test_result: {
    model_id: string;
    status: string;
    response_time?: number;
    test_response?: string;
    tokens_generated?: number;
    error?: string;
  };
  capabilities: string[];
  state: string;
}

export interface ModelList {
  lmstudio: {
    available: boolean;
    models: any[];
    loaded: string[];
    total_count: number;
    loaded_count: number;
    error?: string;
  };
  other_providers: Record<string, any>;
}

// API Functions

// Health Check APIs
export const getHealthStatus = async (): Promise<HealthStatus> => {
  const response = await apiClient.get('/api/v1/llm/health');
  return response.data;
};

export const getModels = async (): Promise<ModelList> => {
  const response = await apiClient.get('/api/v1/llm/models');
  return response.data;
};

export const testModel = async (modelId: string, prompt?: string): Promise<ModelTestResult> => {
  const params = new URLSearchParams();
  params.append('model_id', modelId);
  if (prompt) {
    params.append('prompt', prompt);
  }
  
  const response = await apiClient.post(`/api/v1/llm/test-model?${params.toString()}`);
  return response.data;
};

export const getModelDetails = async (modelId: string): Promise<any> => {
  const response = await apiClient.get(`/api/v1/llm/model/${encodeURIComponent(modelId)}`);
  return response.data;
};

// Execution APIs
export const createExecution = async (data: ExecutionCreate): Promise<Execution> => {
  const response = await apiClient.post('/api/v1/agents/resume-builder', data);
  return response.data;
};

export const getExecutions = async (): Promise<Execution[]> => {
  const response = await apiClient.get('/api/v1/executions');
  return response.data;
};

export const getExecution = async (executionId: string): Promise<Execution> => {
  const response = await apiClient.get(`/api/v1/executions/${executionId}`);
  return response.data;
};

export const downloadResume = async (executionId: string): Promise<Blob> => {
  const response = await apiClient.get(`/api/v1/agents/resume-builder/${executionId}/download`, {
    responseType: 'blob',
  });
  return response.data;
};

// Candidate APIs
export const getCandidates = async (): Promise<Candidate[]> => {
  const response = await apiClient.get('/api/v1/candidates');
  return response.data;
};

export const createCandidate = async (data: CandidateCreate): Promise<Candidate> => {
  const response = await apiClient.post('/api/v1/candidates', data);
  return response.data;
};

export const getCandidate = async (candidateId: string): Promise<Candidate> => {
  const response = await apiClient.get(`/api/v1/candidates/${candidateId}`);
  return response.data;
};

export const updateCandidate = async (candidateId: string, data: Partial<Candidate>): Promise<Candidate> => {
  const response = await apiClient.put(`/api/v1/candidates/${candidateId}`, data);
  return response.data;
};

export const uploadCandidateExperience = async (candidateId: string, file: File): Promise<any> => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await apiClient.post(`/api/v1/candidates/${candidateId}/experience`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const searchCandidateExperience = async (candidateId: string, query: string): Promise<any> => {
  const response = await apiClient.get(`/api/v1/candidates/${candidateId}/search?query=${encodeURIComponent(query)}`);
  return response.data;
};

// Generic API utilities
export const get = async (url: string): Promise<any> => {
  const response = await apiClient.get(url);
  return response.data;
};

export const post = async (url: string, data?: any): Promise<any> => {
  const response = await apiClient.post(url, data);
  return response.data;
};

export const put = async (url: string, data?: any): Promise<any> => {
  const response = await apiClient.put(url, data);
  return response.data;
};

export const del = async (url: string): Promise<any> => {
  const response = await apiClient.delete(url);
  return response.data;
};