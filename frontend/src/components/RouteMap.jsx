import { useEffect } from 'react';
import { MapContainer, Marker, Polyline, Popup, TileLayer, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix default Leaflet marker icons in Vite builds
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

const MODE_COLORS = {
  metro: '#D32F2F',
  bus: '#24765A',
  bike: '#123B32',
  combined: '#7C3AED',
};

function createDotIcon(color, size = 12) {
  return L.divIcon({
    className: 'custom-map-dot',
    html: `<div style="width:${size}px;height:${size}px;border-radius:9999px;background:${color};border:2px solid #ffffff;box-shadow:0 1px 4px rgba(0,0,0,0.35);"></div>`,
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
  });
}

function FitBounds({ points }) {
  const map = useMap();
  useEffect(() => {
    if (!points || points.length === 0) return;
    if (points.length === 1) {
      map.setView(points[0], 13);
      return;
    }
    const bounds = L.latLngBounds(points);
    map.fitBounds(bounds, { padding: [36, 36], maxZoom: 14 });
  }, [map, points]);
  return null;
}

export default function RouteMap({
  geometry = [],
  waypoints = [],
  transportType = 'bike',
  heightClass = 'h-80 md:h-96',
}) {
  const defaultCenter = [17.4375, 78.4483]; // Ameerpet, Hyderabad
  const polylinePoints = geometry && geometry.length > 0
    ? geometry
    : waypoints.map((w) => [w.lat, w.lng]);

  const color = MODE_COLORS[transportType] || '#123B32';
  const fitPoints = polylinePoints.length > 0 ? polylinePoints : [defaultCenter];

  return (
    <div className={`w-full overflow-hidden rounded-2xl border border-slate-200 ${heightClass}`}>
      <MapContainer center={defaultCenter} zoom={12} scrollWheelZoom={false} className="h-full w-full">
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <FitBounds points={fitPoints} />
        {polylinePoints.length > 1 && (
          <Polyline positions={polylinePoints} pathOptions={{ color, weight: 5, opacity: 0.85 }} />
        )}
        {waypoints.map((wp, idx) => {
          const isTerminal = wp.kind === 'start' || wp.kind === 'end';
          const isInterchange = wp.kind === 'interchange';
          const dotColor =
            wp.kind === 'start'
              ? '#123B32'
              : wp.kind === 'end'
              ? '#D32F2F'
              : isInterchange
              ? '#F59E0B'
              : color;

          return (
            <Marker
              key={`${wp.name}-${idx}`}
              position={[wp.lat, wp.lng]}
              icon={isTerminal ? new L.Icon.Default() : createDotIcon(dotColor, isInterchange ? 15 : 11)}
            >
              <Popup>
                <div className="text-xs">
                  <p className="font-bold text-[#123B32]">{wp.name}</p>
                  <p className="capitalize text-[#738078]">{wp.kind}</p>
                </div>
              </Popup>
            </Marker>
          );
        })}
      </MapContainer>
    </div>
  );
}
