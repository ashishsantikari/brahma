// Simplified API hooks without React Query for initial testing
import { useState, useEffect } from 'react';

// Simple types for now
export interface HealthStatus {
  status: string;
  available_providers: string[];
  summary: any;
  recommendations: string[];
  lmstudio_status: string;
  server_details: any;
  database_health: {
    sqlite: {
      status: string;
      details: {
        response_time: number;
        candidates_count: number;
        executions_count: number;
        message: string;
        error?: string;
      };
    };
    chromadb: {
      status: string;
      details: {
        response_time: number;
        collections_status: string;
        message: string;
        error?: string;
      };
    };
  };
}

export interface Execution {
  id: string;
  agent_type: string;
  status: string;
  input_data: any;
  output_data?: any;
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

export interface ExecutionCreate {
  agent_type: string;
  input_data: any;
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

// Import API base URL
import { API_BASE_URL } from '@/services/api';

// Basic fetch function
async function apiCall(url: string, options: RequestInit = {}): Promise<any> {
  try {
    const response = await fetch(`${API_BASE_URL}${url}`, {
      method: 'GET', // Default to GET, can be overridden
      headers: {
        'Content-Type': 'application/json',
      },
      ...options,
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    return response.json();
  } catch (error: any) {
    throw new Error(`Network Error: ${error.message}`);
  }
}

// Simple hooks
export const useHealthCheck = () => {
  const [data, setData] = useState<HealthStatus | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadHealth = async () => {
      try {
        const healthData = await apiCall('/api/v1/llm/health');
        setData(healthData);
      } catch (error: any) {
        console.error('Health check failed:', error);
      } finally {
        setLoading(false);
      }
    };

    loadHealth();
  }, []);

  return { data, loading, error: null };
};

export const useExecutions = () => {
  const [data, setData] = useState<Execution[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadExecutions = async () => {
      try {
        const executionsData = await apiCall('/api/v1/executions');
        setData(executionsData);
      } catch (error: any) {
        console.error('Executions fetch failed:', error);
      } finally {
        setLoading(false);
      }
    };

    loadExecutions();
  }, []);

  return { data, loading };
};

export const useCreateExecution = () => {
  const [loading, setLoading] = useState(false);

  const create = async (data: ExecutionCreate) => {
    setLoading(true);
    try {
      const result = await apiCall('/api/v1/agents/resume-builder', {
        method: 'POST',
        body: JSON.stringify(data),
      });
      console.log('Execution created successfully:', result);
      return result;
    } catch (error: any) {
      console.error('Failed to create execution:', error);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  return { create, loading };
};

export const useCandidates = () => {
  const [data, setData] = useState<Candidate[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadCandidates = async () => {
      try {
        const candidatesData = await apiCall('/api/v1/candidates');
        setData(candidatesData);
      } catch (error: any) {
        console.error('Candidates fetch failed:', error);
      } finally {
        setLoading(false);
      }
    };

    loadCandidates();
  }, []);

  return { data, loading };
};

export const useCandidate = (candidateId: string) => {
  const [data, setData] = useState<Candidate | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!candidateId) {
      setData(null);
      setLoading(false);
      return;
    }

    const loadCandidate = async () => {
      try {
        const candidateData = await apiCall(`/api/v1/candidates/${candidateId}`);
        setData(candidateData);
      } catch (error: any) {
        console.error('Candidate fetch failed:', error);
      } finally {
        setLoading(false);
      }
    };

    loadCandidate();
  }, [candidateId]);

  return { data, loading };
};