import { create } from 'zustand';

/**
 * Store for current trip planning state.
 */
const useTripStore = create((set) => ({
  // Trip creation form
  tripForm: {
    destination: '',
    departure_city: '',
    start_date: '',
    end_date: '',
    total_days: 3,
    num_adults: 1,
    num_children: 0,
    total_budget: 5000,
    transport_preference: 'SMART',
    special_requirements: '',
  },

  // Current trip data
  currentTripId: null,
  tripData: null,
  planData: null,

  // Planning status
  planStatus: null,
  planProgress: 0,

  setTripForm: (updates) =>
    set((state) => ({
      tripForm: { ...state.tripForm, ...updates },
    })),

  setCurrentTripId: (id) => set({ currentTripId: id }),

  setTripData: (data) => set({ tripData: data }),

  setPlanData: (data) => set({ planData: data }),

  setPlanStatus: (status) => set({ planStatus: status }),

  setPlanProgress: (progress) => set({ planProgress: progress }),

  resetTrip: () =>
    set({
      currentTripId: null,
      tripData: null,
      planData: null,
      planStatus: null,
      planProgress: 0,
    }),
}));

export default useTripStore;
