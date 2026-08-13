import { useState, useCallback } from 'react';
import { AxiosError } from 'axios';
import { apiClient } from '@/utils/api';
import { ApiError } from '@/types';

interface UseApiState<T> {
  data: T | null;
  loading: boolean;
  error: ApiError | null;
}

export function useApi<T>() {
  const [state, setState] = useState<UseApiState<T>>({
    data: null,
    loading: false,
    error: null,
  });

  const execute = useCallback(
    async (promise: Promise<any>) => {
      setState({ data: null, loading: true, error: null });
      try {
        const response = await promise;
        setState({ data: response.data, loading: false, error: null });
        return response.data;
      } catch (err) {
        const error = err as AxiosError<ApiError>;
        
        // Handle different error scenarios
        let apiError: ApiError;
        
        if (error.response?.data) {
          // Backend returned a structured error
          apiError = {
            error: error.response.data.error || 'Unknown Error',
            message: error.response.data.message || error.message,
            details: error.response.data.details,
          };
        } else if (error.message === 'Network Error') {
          // Network connectivity issue
          apiError = {
            error: 'Network Error',
            message: 'Unable to connect to the server. Please check your connection.',
            details: undefined,
          };
        } else if (error.code === 'ECONNABORTED') {
          // Request timeout
          apiError = {
            error: 'Request Timeout',
            message: 'The request took too long. Please try again.',
            details: undefined,
          };
        } else {
          // Generic error
          apiError = {
            error: 'Request Failed',
            message: error.message || 'An error occurred while processing your request.',
            details: undefined,
          };
        }
        
        setState({ data: null, loading: false, error: apiError });
        throw apiError;
      }
    },
    []
  );

  const reset = useCallback(() => {
    setState({ data: null, loading: false, error: null });
  }, []);

  return {
    ...state,
    execute,
    reset,
  };
}

export function useScreenings() {
  const api = useApi();

  const listScreenings = useCallback(async () => {
    return api.execute(apiClient.listScreenings());
  }, [api.execute]);

  const getScreening = useCallback(
    async (screeningId: string) => {
      return api.execute(apiClient.getScreening(screeningId));
    },
    [api.execute]
  );

  const createScreening = useCallback(
    async (data: { job_description: string; screening_name: string }) => {
      return api.execute(apiClient.createScreening(data));
    },
    [api.execute]
  );

  const analyzeScreening = useCallback(
    async (screeningId: string, files: File[]) => {
      return api.execute(apiClient.analyzeScreening(screeningId, files));
    },
    [api.execute]
  );

  return {
    ...api,
    listScreenings,
    getScreening,
    createScreening,
    analyzeScreening,
  };
}

export function useCandidates() {
  const api = useApi();

  const getCandidateDetails = useCallback(
    async (candidateId: string) => {
      return api.execute(apiClient.getCandidateDetails(candidateId));
    },
    [api.execute]
  );

  const getCandidateEvidence = useCallback(
    async (candidateId: string) => {
      return api.execute(apiClient.getCandidateEvidence(candidateId));
    },
    [api.execute]
  );

  const compareCandidates = useCallback(
    async (screeningId: string, candidateIds: string[]) => {
      return api.execute(
        apiClient.compareCandidates({
          screening_id: screeningId,
          candidate_ids: candidateIds,
        })
      );
    },
    [api.execute]
  );

  return {
    ...api,
    getCandidateDetails,
    getCandidateEvidence,
    compareCandidates,
  };
}
