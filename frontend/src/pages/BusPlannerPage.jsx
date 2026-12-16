import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowLeftRight,
  Bus,
  Clock,
  Compass,
  Info,
  Search,
} from 'lucide-react';
import { transportAPI } from '../services/api';

const RouteMap = lazy(() => import('../components/RouteMap'));

export default function BusPlannerPage() {
  const [stops, setStops] = useState([]);
  const [routes, setRoutes] = useState([]);
  const [stopSearch, setStopSearch] = useState('');
  const [fromStop, setFromStop] = useState('Secunderabad');
  const [toStop, setToStop] = useState('Kukatpally');
  const [busPlan, setBusPlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [planning, setPlanning] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    transportAPI
      .bus()
      .then((data) => {
        setStops(data.stops || []);
        setRoutes(data.routes || []);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const filteredStops = useMemo(() => {
    const q = stopSearch.trim().toLowerCase();
    if (!q) return stops;
    return stops.filter(
      (s) =>
        s.name.toLowerCase().includes(q) ||
        s.area.toLowerCase().includes(q) ||
        s.city.toLowerCase().includes(q)
    );
  }, [stops, stopSearch]);

  const handlePlan = async (e) => {
    if (e) e.preventDefault();
    setError('');
    setPlanning(true);
    try {
      const plan = await transportAPI.busPlan(fromStop, toStop);
      setBusPlan(plan);
    } catch (err) {
      setError(err.message);
      setBusPlan(null);
    } finally {
      setPlanning(false);
    }
  };

  useEffect(() => {
    if (stops.length > 0 && !busPlan) {
      handlePlan();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [stops]);

  const swapStops = () => {
    setFromStop(toStop);
    setToStop(fromStop);
  };

  const mapWaypoints = useMemo(() => {
    if (busPlan?.waypoints?.length) return busPlan.waypoints;
    return stops.map((s) => ({
      name: s.name,
      lat: s.latitude,
      lng: s.longitude,
      kind: 'bus',
    }));
  }, [busPlan, stops]);

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-extrabold text-[#123B32]">
            <Bus className="h-7 w-7 text-[#24765A]" />
            <span>TSRTC &amp; RTC Bus Journey Planner</span>
          </h1>
          <p className="mt-1 text-sm text-[#738078]">
            Search bus stops, find direct or 1-transfer curated TSRTC/APSRTC routes, and inspect route maps.
          </p>
        </div>
        <Link
          to={`/planner?from=${encodeURIComponent(fromStop)}&to=${encodeURIComponent(toStop)}`}
          className="btn-secondary"
        >
          <Compass className="h-4 w-4" />
          <span>Compare with Metro &amp; Bike</span>
        </Link>
      </div>

      <div className="flex items-start gap-2 rounded-2xl border border-amber-200 bg-amber-50 p-3.5 text-xs text-amber-900">
        <Info className="mt-0.5 h-4 w-4 shrink-0" />
        <span>
          Curated Route Dataset Notice: Fares, durations, and route stops are curated TSRTC/APSRTC reference estimates. Live TSRTC bus GPS tracking is not connected.
        </span>
      </div>

      <form onSubmit={handlePlan} className="card-surface p-6">
        <div className="grid items-end gap-4 md:grid-cols-12">
          <div className="md:col-span-3">
            <label className="mb-1 block text-xs font-semibold">Search Bus Stop</label>
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#738078]" />
              <input
                type="text"
                value={stopSearch}
                onChange={(e) => setStopSearch(e.target.value)}
                placeholder="Filter stops (e.g., Gachibowli, Koti)"
                className="input-field pl-9"
              />
            </div>
          </div>

          <div className="md:col-span-4">
            <label className="mb-1 block text-xs font-semibold">Starting Bus Stop</label>
            <select
              value={fromStop}
              onChange={(e) => setFromStop(e.target.value)}
              className="input-field"
            >
              {filteredStops.map((s) => (
                <option key={s.id} value={s.area}>
                  {s.name} ({s.area}, {s.city})
                </option>
              ))}
            </select>
          </div>

          <div className="flex justify-center md:col-span-1">
            <button
              type="button"
              onClick={swapStops}
              className="rounded-xl border border-slate-200 p-2.5 text-[#123B32] hover:bg-emerald-50"
              title="Swap stops"
            >
              <ArrowLeftRight className="h-4 w-4" />
            </button>
          </div>

          <div className="md:col-span-4">
            <label className="mb-1 block text-xs font-semibold">Destination Bus Stop</label>
            <select
              value={toStop}
              onChange={(e) => setToStop(e.target.value)}
              className="input-field"
            >
              {filteredStops.map((s) => (
                <option key={s.id} value={s.area}>
                  {s.name} ({s.area}, {s.city})
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="mt-4 flex justify-end">
          <button type="submit" disabled={planning || loading} className="btn-primary">
            <Bus className="h-4 w-4" />
            <span>{planning ? 'Searching Bus Routes...' : 'Find Bus Route'}</span>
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
        <div className="space-y-4 lg:col-span-5">
          {busPlan && (
            <div className="card-surface p-6">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h2 className="text-lg font-bold text-[#123B32]">{busPlan.route_title}</h2>
                  <p className="text-xs text-[#738078]">{busPlan.route_subtitle}</p>
                </div>
                <span className="rounded-full bg-amber-50 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800">
                  Estimated
                </span>
              </div>

              <div className="mt-4 grid grid-cols-3 gap-3 rounded-xl bg-[#F6F8F6] p-3 text-xs">
                <div>
                  <span className="text-[#738078]">Est. Fare</span>
                  <p className="text-base font-extrabold text-[#24765A]">
                    ₹{busPlan.estimated_cost_inr.toFixed(0)}
                  </p>
                </div>
                <div>
                  <span className="text-[#738078]">Est. Time</span>
                  <p className="flex items-center gap-1 font-bold text-[#17221E]">
                    <Clock className="h-3.5 w-3.5 text-[#24765A]" /> ~{busPlan.estimated_duration_min} min
                  </p>
                </div>
                <div>
                  <span className="text-[#738078]">Transfers</span>
                  <p className="font-bold text-[#17221E]">{busPlan.transfers}</p>
                </div>
              </div>

              <ul className="mt-4 space-y-1.5 text-xs text-[#17221E]">
                {busPlan.instructions.map((step, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <span className="font-bold text-[#24765A]">{i + 1}.</span>
                    <span>{step}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Curated Bus Directory */}
          <div className="card-surface p-5">
            <h3 className="text-sm font-bold text-[#123B32]">Curated TSRTC / APSRTC Corridors ({routes.length})</h3>
            <div className="mt-3 max-h-72 space-y-2 overflow-y-auto pr-1">
              {routes.map((r) => (
                <div key={r.id} className="rounded-xl border border-slate-200 bg-[#F6F8F6] p-3 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-[#123B32]">{r.route_code}</span>
                    <span className="font-semibold text-[#24765A]">
                      {r.distance_km} km · ~₹{r.estimated_fare_inr}
                    </span>
                  </div>
                  <p className="mt-0.5 font-medium text-[#17221E]">{r.route_name}</p>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="card-surface p-4 lg:col-span-7">
          <Suspense fallback={<div className="h-96 rounded-xl bg-slate-100" />}>
            <RouteMap
              geometry={busPlan?.route_geometry || []}
              waypoints={mapWaypoints}
              transportType="bus"
              distanceKm={busPlan?.distance_km ?? null}
              durationMin={busPlan?.estimated_duration_min ?? null}
              heightClass="h-96 lg:h-[520px]"
            />
          </Suspense>
        </div>
      </div>
    </div>
  );
}
