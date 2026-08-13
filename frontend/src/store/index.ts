import { create } from 'zustand';
import { ScreeningResults, DetailedCandidateResult } from '@/types';

interface AppState {
  // UI State
  sidebarOpen: boolean;
  setSidebarOpen: (open: boolean) => void;

  // Screening State
  currentScreening: ScreeningResults | null;
  setCurrentScreening: (screening: ScreeningResults | null) => void;
  screenings: ScreeningResults[];
  setScreenings: (screenings: ScreeningResults[]) => void;

  // Candidate State
  selectedCandidate: DetailedCandidateResult | null;
  setSelectedCandidate: (candidate: DetailedCandidateResult | null) => void;
  comparisonCandidates: DetailedCandidateResult[];
  setComparisonCandidates: (candidates: DetailedCandidateResult[]) => void;
  addComparisonCandidate: (candidate: DetailedCandidateResult) => void;
  removeComparisonCandidate: (candidateId: string) => void;

  // Loading State
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;
  loadingMessage?: string;
  setLoadingMessage: (message?: string) => void;

  // Error State
  error?: string;
  setError: (error?: string) => void;

  // Filter & Sort State
  candidateFilter: {
    minScore: number;
    recommendation: string | null;
    searchText: string;
  };
  setCandidateFilter: (filter: Partial<AppState['candidateFilter']>) => void;

  sortBy: 'score' | 'name' | 'rank';
  setSortBy: (sortBy: 'score' | 'name' | 'rank') => void;
}

export const useAppStore = create<AppState>((set) => ({
  // UI State
  sidebarOpen: true,
  setSidebarOpen: (open) => set({ sidebarOpen: open }),

  // Screening State
  currentScreening: null,
  setCurrentScreening: (screening) => set({ currentScreening: screening }),
  screenings: [],
  setScreenings: (screenings) => set({ screenings }),

  // Candidate State
  selectedCandidate: null,
  setSelectedCandidate: (candidate) => set({ selectedCandidate: candidate }),
  comparisonCandidates: [],
  setComparisonCandidates: (candidates) => set({ comparisonCandidates: candidates }),
  addComparisonCandidate: (candidate) =>
    set((state) => {
      if (state.comparisonCandidates.length >= 4) return state;
      if (state.comparisonCandidates.some((c) => c.candidate_id === candidate.candidate_id)) {
        return state;
      }
      return {
        comparisonCandidates: [...state.comparisonCandidates, candidate],
      };
    }),
  removeComparisonCandidate: (candidateId) =>
    set((state) => ({
      comparisonCandidates: state.comparisonCandidates.filter(
        (c) => c.candidate_id !== candidateId
      ),
    })),

  // Loading State
  isLoading: false,
  setIsLoading: (loading) => set({ isLoading: loading }),
  setLoadingMessage: (message) => set({ loadingMessage: message }),

  // Error State
  setError: (error) => set({ error }),

  // Filter & Sort State
  candidateFilter: {
    minScore: 0,
    recommendation: null,
    searchText: '',
  },
  setCandidateFilter: (filter) =>
    set((state) => ({
      candidateFilter: {
        ...state.candidateFilter,
        ...filter,
      },
    })),

  sortBy: 'score',
  setSortBy: (sortBy) => set({ sortBy }),
}));
