import axios, { AxiosInstance, AxiosError } from 'axios';
import { ApiError } from '@/types';

// Use relative path so vite proxy handles it
const API_BASE_URL = '/api';

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 30000,
    });

    // Add request interceptor
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('auth_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Add response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError<ApiError>) => {
        // Log the error for debugging
        console.error('API Error:', {
          status: error.status,
          statusCode: error.response?.status,
          data: error.response?.data,
          message: error.message,
          code: error.code,
        });
        
        if (error.response?.status === 401) {
          localStorage.removeItem('auth_token');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // Screenings endpoints
  createScreening(data: {
    job_description: string;
    screening_name: string;
  }) {
    return this.client.post('/screenings', data);
  }

  listScreenings() {
    return this.client.get('/screenings');
  }

  getScreening(screeningId: string) {
    return this.client.get(`/screenings/${screeningId}`);
  }

  uploadResumes(screeningId: string, files: File[]) {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append('files', file);
    });
    return this.client.post(`/screenings/${screeningId}/resumes`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  }

  analyzeScreening(screeningId: string, files: File[]) {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append('files', file);
    });
    return this.client.post(`/screenings/${screeningId}/analyze`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  }

  // Candidates endpoints
  getCandidateDetails(candidateId: string) {
    return this.client.get(`/candidates/${candidateId}`);
  }

  getCandidateEvidence(candidateId: string) {
    return this.client.get(`/candidates/${candidateId}/evidence`);
  }

  compareCandidates(data: {
    screening_id: string;
    candidate_ids: string[];
  }) {
    return this.client.post('/candidates/compare', data);
  }

  // Health check
  healthCheck() {
    return this.client.get('/health');
  }
}

export const apiClient = new ApiClient();
