/**
 * API client for communicating with the FastAPI backend.
 */

const API_BASE = '/api';

async function request(endpoint, options = {}) {
  const url = `${API_BASE}${endpoint}`;
  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  };

  const response = await fetch(url, config);

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || `Request failed with status ${response.status}`);
  }

  return response.json();
}

// ===== Preferences =====
export function getPreferenceQuestions() {
  return request('/preferences/questions');
}

export function submitPreferences(answers) {
  return request('/preferences/submit', {
    method: 'POST',
    body: JSON.stringify({ answers }),
  });
}

export function getPreference(id) {
  return request(`/preferences/${id}`);
}

// ===== Trips =====
export function createTrip(tripData) {
  return request('/trips', {
    method: 'POST',
    body: JSON.stringify(tripData),
  });
}

export function getTrip(id) {
  return request(`/trips/${id}`);
}

export function getTripFull(id) {
  return request(`/trips/${id}/full`);
}

export function listTrips(params = {}) {
  const query = new URLSearchParams(params).toString();
  return request(`/trips${query ? `?${query}` : ''}`);
}

export function updateTrip(id, tripData) {
  return request(`/trips/${id}`, {
    method: 'PUT',
    body: JSON.stringify(tripData),
  });
}

export function deleteTrip(id) {
  return request(`/trips/${id}`, { method: 'DELETE' });
}

// ===== Planning =====
export function generatePlan(tripId, useRealData = false) {
  return request(`/plan/generate/${tripId}`, {
    method: 'POST',
    body: JSON.stringify({ use_real_data: useRealData }),
  });
}

export function getPlanStatus(tripId) {
  return request(`/plan/status/${tripId}`);
}

export function adjustPlan(tripId, feedback) {
  return request(`/plan/adjust/${tripId}`, {
    method: 'POST',
    body: JSON.stringify(feedback),
  });
}

// ===== Map =====
export function geocode(address) {
  return request(`/map/geocode?address=${encodeURIComponent(address)}`);
}

export function getRoute(originLat, originLng, destLat, destLng, mode = 'driving') {
  return request(
    `/map/route?origin_lat=${originLat}&origin_lng=${originLng}&dest_lat=${destLat}&dest_lng=${destLng}&mode=${mode}`
  );
}

// ===== Weather =====
export function getWeatherForecast(city, days = 7) {
  return request(`/weather/forecast?city=${encodeURIComponent(city)}&days=${days}`);
}

export function getCurrentWeather(city) {
  return request(`/weather/current?city=${encodeURIComponent(city)}`);
}
