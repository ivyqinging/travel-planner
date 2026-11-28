/**
 * Interactive map component using Leaflet / react-leaflet.
 * Shows markers for all trip locations, with popups and route polylines.
 */
import { useEffect, useMemo, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix default marker icon paths in bundled apps
import iconUrl from 'leaflet/dist/images/marker-icon.png';
import iconRetinaUrl from 'leaflet/dist/images/marker-icon-2x.png';
import shadowUrl from 'leaflet/dist/images/marker-shadow.png';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({ iconUrl, iconRetinaUrl, shadowUrl });

// Custom colored marker icons
const markerIcons = {
  SIGHTSEEING: new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
    shadowUrl,
    iconSize: [25, 41], iconAnchor: [12, 41], popupAnchor: [1, -34], shadowSize: [41, 41],
  }),
  DINING: new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-orange.png',
    shadowUrl,
    iconSize: [25, 41], iconAnchor: [12, 41], popupAnchor: [1, -34], shadowSize: [41, 41],
  }),
  HOTEL: new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png',
    shadowUrl,
    iconSize: [25, 41], iconAnchor: [12, 41], popupAnchor: [1, -34], shadowSize: [41, 41],
  }),
  TRANSPORT: new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-green.png',
    shadowUrl,
    iconSize: [25, 41], iconAnchor: [12, 41], popupAnchor: [1, -34], shadowSize: [41, 41],
  }),
  default: new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-violet.png',
    shadowUrl,
    iconSize: [25, 41], iconAnchor: [12, 41], popupAnchor: [1, -34], shadowSize: [41, 41],
  }),
};

// China-friendly tile layer (uses Gaode/Amap tile server for Chinese labels)
const TILE_LAYERS = {
  osm: {
    url: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
    attribution: '&copy; OpenStreetMap contributors',
  },
  gaode: {
    url: 'https://webrd0{s}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
    attribution: '&copy; 高德地图',
    subdomains: ['1', '2', '3', '4'],
  },
};

// Component to auto-fit map bounds to markers
function FitBounds({ markers }) {
  const map = useMap();
  useEffect(() => {
    if (markers && markers.length > 0) {
      const bounds = L.latLngBounds(markers.map((m) => [m.lat, m.lng]));
      if (markers.length === 1) {
        map.setView([markers[0].lat, markers[0].lng], 14);
      } else {
        map.fitBounds(bounds, { padding: [40, 40] });
      }
    }
  }, [markers, map]);
  return null;
}

/**
 * MapView — renders an interactive Leaflet map.
 * @param {Array} markers - [{ lat, lng, label, type, dayNumber }]
 * @param {Array} center - [lat, lng] initial center
 * @param {number} zoom - initial zoom level
 * @param {Array} polylines - [{ positions: [[lat,lng],...], color, label }]
 * @param {boolean} interactive - show popups on click
 * @param {string} height - CSS height (default: 400px)
 */
export default function MapView({
  markers = [],
  center = [35.86, 104.19], // China center
  zoom = 5,
  polylines = [],
  interactive = true,
  height = '400px',
}) {
  // Filter valid markers (must have lat/lng)
  const validMarkers = useMemo(() =>
    markers.filter((m) => m && m.lat != null && m.lng != null),
    [markers]
  );

  const mapCenter = validMarkers.length > 0
    ? [validMarkers[0].lat, validMarkers[0].lng]
    : center;

  return (
    <div className="card-base overflow-hidden" style={{ height }}>
      <MapContainer
        center={mapCenter}
        zoom={zoom}
        style={{ height: '100%', width: '100%' }}
        scrollWheelZoom={true}
        zoomControl={true}
      >
        {/* Chinese tile layer */}
        <TileLayer
          url={TILE_LAYERS.gaode.url}
          attribution={TILE_LAYERS.gaode.attribution}
          subdomains={TILE_LAYERS.gaode.subdomains}
        />

        {/* Auto-fit bounds */}
        {validMarkers.length > 0 && <FitBounds markers={validMarkers} />}

        {/* Markers with popups */}
        {validMarkers.map((m, i) => (
          <Marker
            key={`${m.lat}-${m.lng}-${i}`}
            position={[m.lat, m.lng]}
            icon={markerIcons[m.type] || markerIcons.default}
          >
            {interactive && (
              <Popup>
                <div className="text-sm min-w-[120px]">
                  <div className="font-medium text-ink-900">{m.label}</div>
                  {m.type && (
                    <span className="text-xs text-ink-500">
                      {m.type === 'SIGHTSEEING' ? '📍 景点' :
                       m.type === 'DINING' ? '🍽️ 美食' :
                       m.type === 'HOTEL' ? '🏨 住宿' :
                       m.type === 'TRANSPORT' ? '🚗 交通' :
                       m.type === 'REST' ? '☕ 休息' : m.type}
                    </span>
                  )}
                  {m.dayNumber && (
                    <span className="text-xs text-ink-400 ml-2">第{m.dayNumber}天</span>
                  )}
                </div>
              </Popup>
            )}
          </Marker>
        ))}

        {/* Polylines for routes */}
        {polylines.map((poly, i) => (
          <Polyline
            key={`poly-${i}`}
            positions={poly.positions}
            color={poly.color || '#D4A574'}
            weight={4}
            opacity={0.7}
            dashArray={poly.dashed ? '10 10' : undefined}
          >
            {poly.label && (
              <Popup>
                <div className="text-sm">
                  <span className="font-medium">{poly.label}</span>
                </div>
              </Popup>
            )}
          </Polyline>
        ))}
      </MapContainer>
    </div>
  );
}
