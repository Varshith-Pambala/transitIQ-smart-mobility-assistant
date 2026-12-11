import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  AlertCircle,
  ArrowUpDown,
  Bike,
  BookmarkCheck,
  Bus,
  Clock,
  Compass,
  Heart,
  Info,
  Layers,
  Receipt,
  TrainFront,
} from 'lucide-react';
import LocationAutocomplete from '../components/LocationAutocomplete';
import { useAuth } from '../context/AuthContext';
import {
  expenseAPI,
  favouritesAPI,
  journeyAPI,
  locationAPI,
} from '../services/api';

const RouteMap = lazy(() => import('../components/RouteMap'));

const MODE_ICON = {
  metro: TrainFront,
  bus: Bus,
  bike: Bike,
  combined: Layers,
};

export default function JourneyPlannerPage() {
  const { t } = useTranslation();
  const { isAuthenticated, user } = useAuth();
  const [searchParams] = useSearchParams();

  const [locations, setLocations] = useState([]);
  const [source, setSource] = useState(searchParams.get('from') || 'Kukatpally');
  const [destination, setDestination] = useState(searchParams.get('to') || 'HITEC City');
  const [selectedModes, setSelectedModes] = useState(['metro', 'bus', 'bike', 'combined']);
  const [mileage, setMileage] = useState(user?.preferences?.default_mileage_kmpl || 40);
  const [petrolPrice, setPetrolPrice] = useState(user?.preferences?.preferred_petrol_price || 107.41);
  const [sortBy, setSortBy] = useState('fastest');

  const [results, setResults] = useState(null);
  const [activeOption, setActiveOption] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  useEffect(() => {
    locationAPI.list().then(setLocations).catch(() => {});
  }, []);

  const runSearch = async (e) => {
    if (e) e.preventDefault();
    setError('');
    setToast('');
    setLoading(true);
    try {
      const data = await journeyAPI.search({
        source,
        destination,
        preferred_modes: selectedModes,
        mileage_kmpl: Number(mileage) || 40,
        petrol_price_per_litre: Number(petrolPrice) || 107.41,
        bike_model_name: user?.preferences?.preferred_bike_model || 'Personal Bike',
      });
      setResults(data);
      setActiveOption(data.options?.[0] || null);
    } catch (err) {
      setError(err.message);
      setResults(null);
      setActiveOption(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (searchParams.get('from') && searchParams.get('to')) {
      runSearch();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const sortedOptions = useMemo(() => {
    if (!results?.options) return [];
    const copy = [...results.options];
    if (sortBy === 'fastest') return copy.sort((a, b) => a.estimated_duration_min - b.estimated_duration_min);
    if (sortBy === 'cheapest') return copy.sort((a, b) => a.estimated_cost_inr - b.estimated_cost_inr);
    if (sortBy === 'shortest') return copy.sort((a, b) => a.distance_km - b.distance_km);
    if (sortBy === 'transfers') return copy.sort((a, b) => a.transfers - b.transfers);
    return copy;
  }, [results, sortBy]);

  const toggleMode = (mode) => {
    setSelectedModes((prev) =>
      prev.includes(mode) ? (prev.length > 1 ? prev.filter((m) => m !== mode) : prev) : [...prev, mode]
    );
  };

  const handleSaveFavourite = async () => {
    if (!isAuthenticated) {
      setError(t('common.loginRequired'));
      return;
    }
    try {
      await favouritesAPI.create({
        label: `${results?.source?.name || source} to ${results?.destination?.name || destination}`,
        source: results?.source?.name || source,
        destination: results?.destination?.name || destination,
        preferred_transport: activeOption?.transport_type || 'metro',
      });
      setToast('Saved route to Favourites.');
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSaveJourney = async (option) => {
    if (!isAuthenticated) {
      setError(t('common.loginRequired'));
      return;
    }
    try {
      await journeyAPI.search({
        source: results?.source?.name || source,
        destination: results?.destination?.name || destination,
        preferred_modes: [option.transport_type],
        mileage_kmpl: Number(mileage) || 40,
        petrol_price_per_litre: Number(petrolPrice) || 107.41,
        save_selected_mode: option.transport_type,
      });
      setToast(`Saved ${option.transport_type.toUpperCase()} journey to Travel History.`);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleLogExpense = async (option) => {
    if (!isAuthenticated) {
      setError(t('common.loginRequired'));
      return;
    }
    const mode = option.transport_type === 'combined' ? 'metro' : option.transport_type;
    try {
      await expenseAPI.create({
        transport_type: mode,
        amount_inr: option.estimated_cost_inr,
        source: results?.source?.name || source,
        destination: results?.destination?.name || destination,
        distance_km: option.distance_km,
        notes: `${option.route_title}`,
      });
      setToast(`Logged ₹${option.estimated_cost_inr} to your Budget Expenses.`);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div>
        <h1 className="text-2xl font-extrabold text-[#123B32]">{t('planner.title')}</h1>
        <p className="mt-1 text-sm text-[#738078]">{t('planner.subtitle')}</p>
      </div>

      {/* Search Form */}
      <form onSubmit={runSearch} className="card-surface p-6">
        <div className="grid gap-4 md:grid-cols-4">
          <LocationAutocomplete
            label={t('common.source')}
            value={source}
            onChange={setSource}
            locations={locations}
            required
          />
          <LocationAutocomplete
            label={t('common.destination')}
            value={destination}
            onChange={setDestination}
            locations={locations}
            required
          />
          <div>
            <label className="mb-1.5 block text-xs font-semibold">Bike Mileage (km/L)</label>
            <input
              type="number"
              min="5"
              max="150"
              step="0.5"
              value={mileage}
              onChange={(e) => setMileage(e.target.value)}
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-semibold">Petrol Price (₹/L)</label>
            <input
              type="number"
              min="10"
              max="300"
              step="0.01"
              value={petrolPrice}
              onChange={(e) => setPetrolPrice(e.target.value)}
              className="input-field"
            />
          </div>
        </div>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-2">
            {['metro', 'bus', 'bike', 'combined'].map((mode) => {
              const active = selectedModes.includes(mode);
              return (
                <button
                  key={mode}
                  type="button"
                  onClick={() => toggleMode(mode)}
                  className={`rounded-xl px-3 py-1.5 text-xs font-semibold transition ${
                    active
                      ? 'bg-[#123B32] text-white'
                      : 'border border-slate-200 bg-slate-50 text-[#738078]'
                  }`}
                >
                  {t(`transport.${mode}`)}
                </button>
              );
            })}
          </div>

          <button type="submit" disabled={loading} className="btn-primary">
            <Compass className="h-4 w-4" />
            <span>{loading ? t('common.loading') : t('landing.searchNow')}</span>
          </button>
        </div>
      </form>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3.5 text-sm text-rose-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {toast && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3.5 text-sm font-medium text-[#123B32]">
          {toast}
        </div>
      )}

      {results && (
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Left: Route Comparison Cards */}
          <div className="space-y-4 lg:col-span-7">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <ArrowUpDown className="h-4 w-4 text-[#24765A]" />
                <span className="text-xs font-semibold text-[#738078]">{t('planner.sortBy')}:</span>
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                  className="rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-semibold"
                >
                  <option value="fastest">{t('planner.sortFastest')}</option>
                  <option value="cheapest">{t('planner.sortCheapest')}</option>
                  <option value="shortest">{t('planner.sortShortest')}</option>
                  <option value="transfers">{t('planner.sortTransfers')}</option>
                </select>
              </div>
              <button onClick={handleSaveFavourite} className="btn-secondary py-1.5 text-xs">
                <Heart className="h-3.5 w-3.5 text-rose-600" />
                <span>{t('planner.saveFavourite')}</span>
              </button>
            </div>

            {sortedOptions.map((opt) => {
              const Icon = MODE_ICON[opt.transport_type] || Compass;
              const isSelected = activeOption?.route_title === opt.route_title;
              return (
                <div
                  key={opt.route_title}
                  onClick={() => setActiveOption(opt)}
                  className={`card-surface cursor-pointer p-5 transition ${
                    isSelected ? 'ring-2 ring-[#123B32]' : 'hover:border-[#24765A]/40'
                  }`}
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="flex items-start gap-3">
                      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-emerald-50 text-[#123B32]">
                        <Icon className="h-5 w-5" />
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <h3 className="text-base font-bold text-[#123B32]">{opt.route_title}</h3>
                          <span className="rounded-full bg-amber-50 px-2 py-0.5 text-[10px] font-semibold text-amber-800">
                            {t('common.estimateBadge')}
                          </span>
                        </div>
                        <p className="text-xs text-[#738078]">{opt.route_subtitle}</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-xl font-extrabold text-[#24765A]">
                        ₹{opt.estimated_cost_inr.toFixed(opt.transport_type === 'bike' ? 2 : 0)}
                      </p>
                      <p className="text-[11px] text-[#738078]">{opt.cost_label}</p>
                    </div>
                  </div>

                  <div className="mt-4 grid grid-cols-3 gap-3 rounded-xl bg-[#F6F8F6] p-3 text-xs">
                    <div>
                      <span className="text-[#738078]">{t('common.distance')}</span>
                      <p className="font-bold text-[#17221E]">{opt.distance_km} km</p>
                    </div>
                    <div>
                      <span className="text-[#738078]">{t('common.duration')}</span>
                      <p className="flex items-center gap-1 font-bold text-[#17221E]">
                        <Clock className="h-3.5 w-3.5 text-[#24765A]" /> ~{opt.estimated_duration_min} min
                      </p>
                    </div>
                    <div>
                      <span className="text-[#738078]">{t('common.transfers')}</span>
                      <p className="font-bold text-[#17221E]">
                        {opt.transfers === 0 ? t('common.direct') : opt.transfers}
                      </p>
                    </div>
                  </div>

                  {opt.distance_note && (
                    <p className="mt-2.5 flex items-center gap-1.5 text-[11px] text-[#738078]">
                      <Info className="h-3.5 w-3.5 shrink-0 text-[#24765A]" />
                      <span>{opt.distance_note}</span>
                    </p>
                  )}

                  <ul className="mt-3 space-y-1 text-xs text-[#17221E]">
                    {opt.instructions.map((step, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <span className="font-bold text-[#24765A]">•</span>
                        <span>{step}</span>
                      </li>
                    ))}
                  </ul>

                  <div className="mt-4 flex flex-wrap gap-2 border-t border-slate-100 pt-3">
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleSaveJourney(opt);
                      }}
                      className="btn-secondary py-1.5 text-xs"
                    >
                      <BookmarkCheck className="h-3.5 w-3.5" />
                      <span>{t('planner.saveHistory')}</span>
                    </button>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleLogExpense(opt);
                      }}
                      className="btn-primary py-1.5 text-xs"
                    >
                      <Receipt className="h-3.5 w-3.5" />
                      <span>{t('planner.logExpense')}</span>
                    </button>
                  </div>
                </div>
              );
            })}

            {results.unavailable_notes?.length > 0 && (
              <div className="rounded-xl border border-slate-200 bg-white p-4 text-xs text-[#738078]">
                <p className="font-semibold text-[#17221E]">Unavailable Options Note:</p>
                <ul className="mt-1 list-disc pl-4">
                  {results.unavailable_notes.map((n, idx) => (
                    <li key={idx}>{n}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          {/* Right: Interactive Map */}
          <div className="space-y-4 lg:col-span-5">
            <div className="card-surface sticky top-20 p-5">
              <div className="mb-3 flex items-center justify-between">
                <h2 className="text-base font-bold text-[#123B32]">{t('planner.mapTitle')}</h2>
                {activeOption && (
                  <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold capitalize text-[#24765A]">
                    {activeOption.transport_type}
                  </span>
                )}
              </div>
              <Suspense
                fallback={
                  <div className="flex h-80 items-center justify-center rounded-xl bg-slate-100 text-xs text-[#738078]">
                    Loading interactive map...
                  </div>
                }
              >
                <RouteMap
                  geometry={activeOption?.route_geometry || []}
                  waypoints={activeOption?.waypoints || []}
                  transportType={activeOption?.transport_type || 'bike'}
                  heightClass="h-80 lg:h-[460px]"
                />
              </Suspense>
              <p className="mt-3 text-[11px] text-[#738078]">{t('planner.estimateDisclaimer')}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
