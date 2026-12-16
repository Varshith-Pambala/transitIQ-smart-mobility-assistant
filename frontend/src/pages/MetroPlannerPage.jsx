import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowLeftRight,
  Clock,
  Compass,
  Info,
  Search,
  TrainFront,
} from 'lucide-react';
import { transportAPI } from '../services/api';

const RouteMap = lazy(() => import('../components/RouteMap'));

export default function MetroPlannerPage() {
  const [stations, setStations] = useState([]);
  const [operatingRef, setOperatingRef] = useState(null);
  const [stationSearch, setStationSearch] = useState('');
  const [fromStation, setFromStation] = useState('Miyapur');
  const [toStation, setToStation] = useState('HITEC City');
  const [routePlan, setRoutePlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [planning, setPlanning] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    transportAPI
      .metro()
      .then((data) => {
        setStations(data.stations || []);
        setOperatingRef(data.operating_reference || null);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const filteredStations = useMemo(() => {
    const q = stationSearch.trim().toLowerCase();
    if (!q) return stations;
    return stations.filter(
      (s) =>
        s.name.toLowerCase().includes(q) ||
        s.code.toLowerCase().includes(q) ||
        s.line_name.toLowerCase().includes(q)
    );
  }, [stations, stationSearch]);

  const handlePlan = async (e) => {
    if (e) e.preventDefault();
    setError('');
    setPlanning(true);
    try {
      const plan = await transportAPI.metroPlan(fromStation, toStation);
      setRoutePlan(plan);
    } catch (err) {
      setError(err.message);
      setRoutePlan(null);
    } finally {
      setPlanning(false);
    }
  };

  useEffect(() => {
    if (stations.length > 0 && !routePlan) {
      handlePlan();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [stations]);

  const swapStations = () => {
    setFromStation(toStation);
    setToStation(fromStation);
  };

  const mapWaypoints = useMemo(() => {
    if (routePlan?.waypoints?.length) return routePlan.waypoints;
    return stations.map((s) => ({
      name: s.name,
      lat: s.latitude,
      lng: s.longitude,
      kind: s.is_interchange ? 'interchange' : 'metro',
      line_color: s.line_color,
      line_name: s.line_name,
    }));
  }, [routePlan, stations]);

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-extrabold text-[#123B32]">
            <TrainFront className="h-7 w-7 text-rose-700" />
            <span>Hyderabad Metro Rail Journey Planner</span>
          </h1>
          <p className="mt-1 text-sm text-[#738078]">
            Search Red, Blue, and Green Line stations, plan station-to-station interchanges, and view fares &amp; route maps.
          </p>
        </div>
        <Link
          to={`/planner?from=${encodeURIComponent(fromStation)}&to=${encodeURIComponent(toStation)}`}
          className="btn-secondary"
        >
          <Compass className="h-4 w-4" />
          <span>Compare with Bus &amp; Bike</span>
        </Link>
      </div>

      {/* Operating & Transparency Banner */}
      <div className="grid gap-3 rounded-2xl border border-slate-200 bg-white p-4 text-xs md:grid-cols-3">
        <div>
          <span className="font-bold text-[#123B32]">Operating Hours (Reference):</span>
          <p className="mt-0.5 text-[#738078]">
            First train: {operatingRef?.first_train || '~06:00 AM'} · Last train: {operatingRef?.last_train || '~11:00 PM'}
          </p>
        </div>
        <div>
          <span className="font-bold text-[#123B32]">Operating Days:</span>
          <p className="mt-0.5 text-[#738078]">
            {operatingRef?.operating_days || 'Daily (Mon–Sun; public holidays may vary)'}
          </p>
        </div>
        <div>
          <span className="font-bold text-[#123B32]">Data Freshness Notice:</span>
          <p className="mt-0.5 text-[#738078]">
            Curated station network &amp; fare-slab estimates. Live train arrival times are unavailable.
          </p>
        </div>
      </div>

      {/* Station Route Form */}
      <form onSubmit={handlePlan} className="card-surface p-6">
        <div className="grid items-end gap-4 md:grid-cols-12">
          <div className="md:col-span-3">
            <label className="mb-1 block text-xs font-semibold">Search Station</label>
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#738078]" />
              <input
                type="text"
                value={stationSearch}
                onChange={(e) => setStationSearch(e.target.value)}
                placeholder="Filter stations (e.g., ESI, Raidurg)"
                className="input-field pl-9"
              />
            </div>
          </div>

          <div className="md:col-span-4">
            <label className="mb-1 block text-xs font-semibold">Starting Station</label>
            <select
              value={fromStation}
              onChange={(e) => setFromStation(e.target.value)}
              className="input-field"
            >
              {filteredStations.map((s) => (
                <option key={s.code} value={s.name}>
                  {s.name} ({s.line_name} · {s.code})
                </option>
              ))}
            </select>
          </div>

          <div className="flex justify-center md:col-span-1">
            <button
              type="button"
              onClick={swapStations}
              className="rounded-xl border border-slate-200 p-2.5 text-[#123B32] hover:bg-emerald-50"
              title="Swap stations"
            >
              <ArrowLeftRight className="h-4 w-4" />
            </button>
          </div>

          <div className="md:col-span-4">
            <label className="mb-1 block text-xs font-semibold">Destination Station</label>
            <select
              value={toStation}
              onChange={(e) => setToStation(e.target.value)}
              className="input-field"
            >
              {filteredStations.map((s) => (
                <option key={s.code} value={s.name}>
                  {s.name} ({s.line_name} · {s.code})
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="mt-4 flex justify-end">
          <button type="submit" disabled={planning || loading} className="btn-primary">
            <TrainFront className="h-4 w-4" />
            <span>{planning ? 'Calculating Metro Route...' : 'Find Metro Route'}</span>
          </button>
        </div>
      </form>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3.5 text-sm text-rose-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Route Itinerary */}
        <div className="space-y-4 lg:col-span-5">
          {routePlan ? (
            <div className="card-surface p-6">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h2 className="text-lg font-bold text-[#123B32]">{routePlan.route_title}</h2>
                  <p className="text-xs text-[#738078]">{routePlan.route_subtitle}</p>
                </div>
                <span className="rounded-full bg-amber-50 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800">
                  Estimated
                </span>
              </div>

              <div className="mt-4 grid grid-cols-3 gap-3 rounded-xl bg-[#F6F8F6] p-3 text-xs">
                <div>
                  <span className="text-[#738078]">Est. Fare</span>
                  <p className="text-base font-extrabold text-[#24765A]">
                    ₹{routePlan.estimated_cost_inr.toFixed(0)}
                  </p>
                </div>
                <div>
                  <span className="text-[#738078]">Est. Time</span>
                  <p className="flex items-center gap-1 font-bold text-[#17221E]">
                    <Clock className="h-3.5 w-3.5 text-[#24765A]" /> ~{routePlan.estimated_duration_min} min
                  </p>
                </div>
                <div>
                  <span className="text-[#738078]">Interchanges</span>
                  <p className="font-bold text-[#17221E]">{routePlan.transfers}</p>
                </div>
              </div>

              <ul className="mt-4 space-y-1.5 text-xs text-[#17221E]">
                {routePlan.instructions.map((step, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <span className="font-bold text-[#24765A]">{i + 1}.</span>
                    <span>{step}</span>
                  </li>
                ))}
              </ul>

              {routePlan.metro_details?.stations && (
                <div className="mt-5 border-t border-slate-100 pt-4">
                  <p className="text-xs font-bold uppercase tracking-wider text-[#738078]">
                    Station Sequence ({routePlan.metro_details.station_count} stations)
                  </p>
                  <div className="mt-2.5 max-h-60 space-y-1.5 overflow-y-auto pr-1">
                    {routePlan.metro_details.stations.map((st, idx) => (
                      <div
                        key={`${st.code}-${idx}`}
                        className="flex items-center justify-between rounded-lg bg-[#F6F8F6] px-3 py-1.5 text-xs"
                      >
                        <div className="flex items-center gap-2">
                          <span
                            className="h-2.5 w-2.5 rounded-full"
                            style={{ backgroundColor: st.line_color }}
                          />
                          <span className="font-semibold text-[#17221E]">{st.name}</span>
                        </div>
                        <span className="text-[11px] text-[#738078]">
                          {st.line_name} · {st.code}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="card-surface p-6 text-sm text-[#738078]">
              Select starting and destination Metro stations to view route steps and interchanges.
            </div>
          )}

          <div className="flex items-start gap-2 rounded-xl border border-slate-200 bg-white p-3.5 text-[11px] text-[#738078]">
            <Info className="mt-0.5 h-4 w-4 shrink-0 text-[#24765A]" />
            <span>
              Interchanges supported: Ameerpet (Red ↔ Blue), Parade Ground / JBS (Blue ↔ Green), and MG Bus Station (Red ↔ Green).
            </span>
          </div>
        </div>

        {/* Interactive Metro Map */}
        <div className="card-surface p-4 lg:col-span-7">
          <Suspense fallback={<div className="h-96 rounded-xl bg-slate-100" />}>
            <RouteMap
              geometry={routePlan?.route_geometry || []}
              waypoints={mapWaypoints}
              transportType="metro"
              distanceKm={routePlan?.distance_km ?? null}
              durationMin={routePlan?.estimated_duration_min ?? null}
              heightClass="h-96 lg:h-[520px]"
            />
          </Suspense>
        </div>
      </div>
    </div>
  );
}
