import { create } from 'zustand';

/**
 * Store for user preference quiz state.
 */
const usePreferenceStore = create((set, get) => ({
  answers: {},
  preferenceId: null,
  profile: null,

  setAnswer: (questionId, answer) =>
    set((state) => ({
      answers: { ...state.answers, [questionId]: answer },
    })),

  setPreferenceId: (id) => set({ preferenceId: id }),

  setProfile: (profile) => set({ profile }),

  reset: () => set({ answers: {}, preferenceId: null, profile: null }),

  getAnswersArray: () => {
    const { answers } = get();
    return Object.entries(answers).map(([questionId, answer]) => ({
      question_id: questionId,
      answer,
    }));
  },
}));

export default usePreferenceStore;
