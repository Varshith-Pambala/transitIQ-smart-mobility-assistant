import { useEffect, useMemo, useRef, useState } from 'react';
import {
  MapContainer,
  Marker,
  Polyline,
  Popup,
  ScaleControl,
  TileLayer,
  useMap,
  useMapEvents,
} from 'react-leaflet';
import L from 'leaflet';
import { Activity, Maximize2, Minimize2, MousePointerClick } from 'lucide-react';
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

function createPinIcon(color, label) {
  return L.divIcon({
    className: 'custom-map-pin',
    html: `<div style="display:flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:9999px;background:${color};color:#fff;font-size:11px;font-weight:700;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,0.35);">${label}</div>`,
    iconSize: [24, 24],
    iconAnchor: [12, 12],
  });
}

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
    map.fitBounds(bounds, { padding: [40, 40], maxZoom: 15 });
  }, [map, points]);
  return null;
}

function MapClickHandler({ pickMode, onMapClick }) {
  useMapEvents({
    click(e) {
      if (pickMode && onMapClick) {
        onMapClick(e.latlng.lat, e.latlng.lng);
      }
    },
  });
  return null;
}

export default function RouteMap({
  geometry = [],
  alternativeRoutes = [],
  selectedAltIndex = 0,
  onSelectAltRoute,
  waypoints = [],
  startMarker = null, // { name, lat, lng }
  endMarker = null,   // { name, lat, lng }
  transportType = 'bike',
  distanceKm = null,
  durationMin = null,
  traffic = null,
  pickMode = null, // null | 'source' | 'destination'
  onMapClick,
  heightClass = 'h-80 md:h-[440px]',
}) {
  const containerRef = useRef(null);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [showTraffic, setShowTraffic] = useState(false);
  const [trafficFilter, setTrafficFilter] = useState('all'); // 'all' | 'low' | 'heavy'

  const defaultCenter = [17.4375, 78.4483];

  const primaryLine = useMemo(() => {
    if (geometry && geometry.length > 0) return geometry;
    if (waypoints.length > 0) return waypoints.map((w) => [w.lat, w.lng]);
    return [];
  }, [geometry, waypoints]);

  const fitPoints = useMemo(() => {
    const pts = [...primaryLine];
    if (startMarker?.lat != null && startMarker?.lng != null) pts.push([startMarker.lat, startMarker.lng]);
    if (endMarker?.lat != null && endMarker?.lng != null) pts.push([endMarker.lat, endMarker.lng]);
    return pts.length > 0 ? pts : [defaultCenter];
  }, [primaryLine, startMarker, endMarker]);

  const filteredTrafficSegments = useMemo(() => {
    if (!showTraffic || !traffic?.segments) return [];
    if (trafficFilter === 'low') {
      return traffic.segments.filter((s) => s.level === 'low');
    }
    if (trafficFilter === 'heavy') {
      return traffic.segments.filter((s) => s.level === 'heavy' || s.level === 'severe');
    }
    return traffic.segments;
  }, [showTraffic, traffic, trafficFilter]);

  useEffect(() => {
    const onFsChange = () => {
      setIsFullscreen(Boolean(document.fullscreenElement));
    };
    document.addEventListener('fullscreenchange', onFsChange);
    return () => document.removeEventListener('fullscreenchange', onFsChange);
  }, []);

  const toggleFullscreen = async () => {
    if (!containerRef.current) return;
    try {
      if (!document.fullscreenElement) {
        await containerRef.current.requestFullscreen();
      } else {
        await document.exitFullscreen();
      }
    } catch {
      setIsFullscreen((prev) => !prev);
    }
  };

  const color = MODE_COLORS[transportType] || '#123B32';

  return (
    <div
      ref={containerRef}
      className={`flex flex-col gap-2.5 rounded-2xl bg-white ${
        isFullscreen ? 'fixed inset-0 z-50 p-4' : ''
      }`}
    >
      {/* Top Map Controls Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-1.5">
          {distanceKm != null && (
            <span className="rounded-lg bg-[#123B32] px-2.5 py-1 text-xs font-bold text-white">
              {distanceKm} km {durationMin ? `· ~${durationMin} min` : ''}
            </span>
          )}

          <button
            type="button"
            onClick={() => setShowTraffic((v) => !v)}
            className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
              showTraffic
                ? 'bg-[#24765A] text-white'
                : 'border border-slate-200 bg-[#F6F8F6] text-[#17221E] hover:bg-emerald-50'
            }`}
          >
            <Activity className="h-3.5 w-3.5" />
            <span>{showTraffic ? 'Hide Traffic' : 'Show Traffic'}</span>
          </button>

          {showTraffic && (
            <>
              <button
                type="button"
                onClick={() => setTrafficFilter('all')}
                className={`rounded-lg px-2 py-1 text-[11px] font-semibold ${
                  trafficFilter === 'all' ? 'bg-slate-800 text-white' : 'bg-slate-100 text-slate-700'
                }`}
              >
                All
              </button>
              <button
                type="button"
                onClick={() => setTrafficFilter('low')}
                className={`rounded-lg px-2 py-1 text-[11px] font-semibold ${
                  trafficFilter === 'low' ? 'bg-green-700 text-white' : 'bg-green-50 text-green-800'
                }`}
              >
                Show Low-Traffic Roads
              </button>
              <button
                type="button"
                onClick={() => setTrafficFilter('heavy')}
                className={`rounded-lg px-2 py-1 text-[11px] font-semibold ${
                  trafficFilter === 'heavy' ? 'bg-red-700 text-white' : 'bg-red-50 text-red-800'
                }`}
              >
                Show Heavy-Traffic Roads
              </button>
            </>
          )}
        </div>

        <button
          type="button"
          onClick={toggleFullscreen}
          className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-semibold text-[#123B32] hover:bg-emerald-50"
          title={isFullscreen ? 'Exit Fullscreen' : 'Fullscreen Map'}
        >
          {isFullscreen ? <Minimize2 className="h-3.5 w-3.5" /> : <Maximize2 className="h-3.5 w-3.5" />}
          <span>{isFullscreen ? 'Exit' : 'Fullscreen'}</span>
        </button>
      </div>

      {/* Pick-on-map banner */}
      {pickMode && (
        <div className="flex items-center gap-2 rounded-xl border border-[#24765A]/30 bg-emerald-50 px-3 py-2 text-xs font-semibold text-[#123B32]">
          <MousePointerClick className="h-4 w-4 text-[#24765A]" />
          <span>
            Click anywhere on the map to set your{' '}
            <strong>{pickMode === 'source' ? 'Starting Location' : 'Destination'}</strong>.
          </span>
        </div>
      )}

      {/* Map Viewport */}
      <div
        className={`relative w-full overflow-hidden rounded-2xl border border-slate-200 ${
          isFullscreen ? 'flex-1' : heightClass
        } ${pickMode ? 'cursor-crosshair' : ''}`}
      >
        <MapContainer center={defaultCenter} zoom={12} scrollWheelZoom={true} className="h-full w-full">
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <ScaleControl position="bottomleft" />
          <FitBounds points={fitPoints} />
          <MapClickHandler pickMode={pickMode} onMapClick={onMapClick} />

          {/* Alternative non-active routes */}
          {alternativeRoutes.map((alt, idx) =>
            idx !== selectedAltIndex && alt.geometry?.length > 1 ? (
              <Polyline
                key={`alt-${idx}`}
                positions={alt.geometry}
                pathOptions={{ color: '#94A3B8', weight: 4, dashArray: '6 6', opacity: 0.75 }}
                eventHandlers={
                  onSelectAltRoute ? { click: () => onSelectAltRoute(idx) } : undefined
                }
              />
            ) : null
          )}

          {/* Primary Route Line (hidden when traffic overlay covers it cleanly) */}
          {primaryLine.length > 1 && !showTraffic && (
            <Polyline positions={primaryLine} pathOptions={{ color, weight: 5, opacity: 0.9 }} />
          )}

          {/* Traffic Overlay Segments */}
          {showTraffic &&
            (filteredTrafficSegments.length > 0 ? (
              filteredTrafficSegments.map((seg, idx) => (
                <Polyline
                  key={`traffic-${idx}`}
                  positions={seg.coordinates}
                  pathOptions={{ color: seg.color, weight: 6, opacity: 0.9 }}
                />
              ))
            ) : primaryLine.length > 1 ? (
              <Polyline
                positions={primaryLine}
                pathOptions={{ color: '#64748B', weight: 5, opacity: 0.75 }}
              />
            ) : null)}

          {/* Explicit Start / End Markers */}
          {startMarker?.lat != null && startMarker?.lng != null && (
            <Marker position={[startMarker.lat, startMarker.lng]} icon={createPinIcon('#123B32', 'A')}>
              <Popup>
                <div className="text-xs">
                  <p className="font-bold text-[#123B32]">Start: {startMarker.name}</p>
                  <p className="text-[#738078]">
                    {startMarker.lat.toFixed(4)}, {startMarker.lng.toFixed(4)}
                  </p>
                </div>
              </Popup>
            </Marker>
          )}

          {endMarker?.lat != null && endMarker?.lng != null && (
            <Marker position={[endMarker.lat, endMarker.lng]} icon={createPinIcon('#D32F2F', 'B')}>
              <Popup>
                <div className="text-xs">
                  <p className="font-bold text-[#D32F2F]">Destination: {endMarker.name}</p>
                  <p className="text-[#738078]">
                    {endMarker.lat.toFixed(4)}, {endMarker.lng.toFixed(4)}
                  </p>
                </div>
              </Popup>
            </Marker>
          )}

          {/* Waypoint Markers (Metro Stations, Bus Stops, Interchanges) */}
          {waypoints.map((wp, idx) => {
            if (wp.kind === 'start' && startMarker?.lat != null) return null;
            if (wp.kind === 'end' && endMarker?.lat != null) return null;
            const isTerminal = wp.kind === 'start' || wp.kind === 'end';
            const isInterchange = wp.kind === 'interchange';
            const dotColor =
              wp.kind === 'start'
                ? '#123B32'
                : wp.kind === 'end'
                ? '#D32F2F'
                : isInterchange
                ? '#F59E0B'
                : wp.line_color || color;

            return (
              <Marker
                key={`${wp.name}-${idx}`}
                position={[wp.lat, wp.lng]}
                icon={
                  isTerminal
                    ? createPinIcon(dotColor, wp.kind === 'start' ? 'A' : 'B')
                    : createDotIcon(dotColor, isInterchange ? 15 : 10)
                }
              >
                <Popup>
                  <div className="text-xs">
                    <p className="font-bold text-[#123B32]">{wp.name}</p>
                    <p className="capitalize text-[#738078]">
                      {wp.line_name ? `${wp.line_name} · ` : ''}
                      {wp.kind}
                    </p>
                  </div>
                </Popup>
              </Marker>
            );
          })}
        </MapContainer>
      </div>

      {/* Traffic Legend & Honest Status Note */}
      {showTraffic && (
        <div className="rounded-xl border border-slate-200 bg-[#F6F8F6] p-3 text-xs">
          <div className="flex flex-wrap items-center gap-4">
            <span className="flex items-center gap-1.5 font-medium">
              <span className="h-2.5 w-2.5 rounded-full bg-green-600" /> Low Traffic
            </span>
            <span className="flex items-center gap-1.5 font-medium">
              <span className="h-2.5 w-2.5 rounded-full bg-orange-600" /> Moderate
            </span>
            <span className="flex items-center gap-1.5 font-medium">
              <span className="h-2.5 w-2.5 rounded-full bg-red-600" /> Heavy
            </span>
            <span className="flex items-center gap-1.5 font-medium">
              <span className="h-2.5 w-2.5 rounded-full bg-slate-500" /> Unavailable
            </span>
          </div>
          <p className="mt-1.5 text-[11px] text-[#738078]">
            {traffic?.explanation ||
              'OSRM road routing does not provide live traffic conditions. Configure MAPBOX_ACCESS_TOKEN or GOOGLE_MAPS_API_KEY on the backend to enable live traffic overlays.'}
          </p>
        </div>
      )}
    </div>
  );
}
