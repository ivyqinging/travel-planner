import { create } from 'zustand';

/**
 * Store for map view state.
 */
const useMapStore = create((set) => ({
  center: [39.9042, 116.4074], // Default: Beijing
  zoom: 12,
  markers: [],
  selectedMarker: null,
  route: null,

  setCenter: (center) => set({ center }),
  setZoom: (zoom) => set({ zoom }),
  setMarkers: (markers) => set({ markers }),
  setSelectedMarker: (marker) => set({ selectedMarker: marker }),
  setRoute: (route) => set({ route }),

  addMarker: (marker) =>
    set((state) => ({ markers: [...state.markers, marker] })),

  clearMarkers: () => set({ markers: [], selectedMarker: null, route: null }),
}));

export default useMapStore;
