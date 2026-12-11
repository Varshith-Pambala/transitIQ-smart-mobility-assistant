import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { useTranslation } from 'react-i18next';
import {
  AlertCircle,
  Bike,
  Calculator,
  Fuel,
  Info,
  PlusCircle,
  Receipt,
  Repeat,
  Save,
} from 'lucide-react';
import LocationAutocomplete from '../components/LocationAutocomplete';
import { useAuth } from '../context/AuthContext';
import { bikeAPI, expenseAPI, locationAPI, petrolAPI } from '../services/api';

const RouteMap = lazy(() => import('../components/RouteMap'));

export default function BikePlannerPage() {
  const { t } = useTranslation();
  const { isAuthenticated, user } = useAuth();

  const [locations, setLocations] = useState([]);
  const [bikes, setBikes] = useState([]);
  const [petrolPrices, setPetrolPrices] = useState([]);

  const [bikeSearch, setBikeSearch] = useState('');
  const [selectedBikeName, setSelectedBikeName] = useState(
    user?.preferences?.preferred_bike_model || 'Hero Splendor Plus'
  );
  const [customBikeName, setCustomBikeName] = useState('');
  const [useCustomBike, setUseCustomBike] = useState(false);

  const [mileage, setMileage] = useState(user?.preferences?.default_mileage_kmpl || 40);
  const [source, setSource] = useState('Kukatpally');
  const [destination, setDestination] = useState('HITEC City');
  const [manualDistance, setManualDistance] = useState('');
  const [petrolCity, setPetrolCity] = useState(user?.preferences?.preferred_petrol_city || 'Hyderabad');
  const [petrolPrice, setPetrolPrice] = useState(user?.preferences?.preferred_petrol_price || 107.41);
  const [petrolSourceLabel, setPetrolSourceLabel] = useState('Reference estimate (editable)');
  const [isRoundTrip, setIsRoundTrip] = useState(false);

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  useEffect(() => {
    Promise.all([
      locationAPI.list().catch(() => []),
      bikeAPI.models().catch(() => []),
      petrolAPI.prices().catch(() => []),
    ]).then(([locs, bikeList, priceList]) => {
      setLocations(locs);
      setBikes(bikeList);
      setPetrolPrices(priceList);
    });
  }, []);

  const filteredBikes = useMemo(() => {
    const q = bikeSearch.trim().toLowerCase();
    if (!q) return bikes;
    return bikes.filter(
      (b) => b.model_name.toLowerCase().includes(q) || b.brand.toLowerCase().includes(q)
    );
  }, [bikes, bikeSearch]);

  const handleSelectBike = (modelName) => {
    setSelectedBikeName(modelName);
    setUseCustomBike(false);
    const found = bikes.find((b) => b.model_name === modelName);
    if (found) {
      setMileage(found.approx_mileage_kmpl);
    }
  };

  const handleSelectPetrolCity = (cityName) => {
    setPetrolCity(cityName);
    const match = petrolPrices.find((p) => p.location_name === cityName);
    if (match) {
      setPetrolPrice(match.price_per_litre);
      setPetrolSourceLabel(
        match.source_type === 'manual' ? 'User-entered manual rate' : 'Reference estimate (editable)'
      );
    }
  };

  const handleSaveCustomBike = async () => {
    if (!isAuthenticated) {
      setError(t('common.loginRequired'));
      return;
    }
    if (!customBikeName.trim()) return;
    try {
      const created = await bikeAPI.createModel({
        brand: 'Custom',
        model_name: customBikeName.trim(),
        approx_mileage_kmpl: Number(mileage) || 40,
      });
      setBikes((prev) => [...prev, created]);
      setSelectedBikeName(created.model_name);
      setUseCustomBike(false);
      setToast(`Saved "${created.model_name}" (${created.approx_mileage_kmpl} km/L) to your bikes.`);
    } catch (err) {
      setError(err.message);
    }
  };

  const calculate = async (saveToHistory = false) => {
    setError('');
    setToast('');
    setLoading(true);
    try {
      const activeBikeName = useCustomBike && customBikeName.trim() ? customBikeName.trim() : selectedBikeName;
      const payload = {
        source: manualDistance ? source || 'Manual Start' : source,
        destination: manualDistance ? destination || 'Manual End' : destination,
        distance_km: manualDistance ? Number(manualDistance) : null,
        bike_model_name: activeBikeName,
        mileage_kmpl: Number(mileage),
        petrol_price_per_litre: Number(petrolPrice),
        petrol_location: petrolCity,
        petrol_source_label: petrolSourceLabel,
        is_round_trip: isRoundTrip,
        save_to_history: saveToHistory,
      };
      const data = await bikeAPI.calculate(payload);
      setResult(data);
      if (saveToHistory && data.saved_history_id) {
        setToast('Bike calculation saved to your Travel History.');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleLogPetrolExpense = async () => {
    if (!isAuthenticated) {
      setError(t('common.loginRequired'));
      return;
    }
    if (!result) return;
    try {
      await expenseAPI.create({
        transport_type: 'bike',
        amount_inr: result.active_cost_inr,
        source: result.source,
        destination: result.destination,
        distance_km: result.active_distance_km,
        fuel_litres: result.active_fuel_litres,
        petrol_price_per_litre: result.petrol_price_per_litre,
        mileage_used_kmpl: result.mileage_kmpl,
        notes: `${result.bike_model_name} (${result.is_round_trip ? 'Round-trip' : 'One-way'})`,
      });
      setToast(`Logged ₹${result.active_cost_inr.toFixed(2)} petrol expense to Budget Manager.`);
    } catch (err) {
      setError(err.message);
    }
  };

  const uniqueCities = useMemo(() => {
    const map = new Map();
    petrolPrices.forEach((p) => {
      if (!map.has(p.location_name)) map.set(p.location_name, p);
    });
    return Array.from(map.values());
  }, [petrolPrices]);

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div>
        <h1 className="flex items-center gap-2.5 text-2xl font-extrabold text-[#123B32]">
          <Bike className="h-7 w-7 text-[#24765A]" />
          <span>{t('bike.title')}</span>
        </h1>
        <p className="mt-1 text-sm text-[#738078]">{t('bike.subtitle')}</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Input Form */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            calculate(false);
          }}
          className="card-surface space-y-5 p-6 lg:col-span-6"
        >
          {/* Searchable Bike Selector */}
          <div>
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold text-[#17221E]">{t('bike.selectBike')}</label>
              <button
                type="button"
                onClick={() => setUseCustomBike((v) => !v)}
                className="text-xs font-semibold text-[#24765A] hover:underline"
              >
                {useCustomBike ? 'Choose from list' : '+ Enter Custom Bike'}
              </button>
            </div>

            {useCustomBike ? (
              <div className="mt-2 flex gap-2">
                <input
                  type="text"
                  value={customBikeName}
                  onChange={(e) => setCustomBikeName(e.target.value)}
                  placeholder="e.g., Suzuki Access 125"
                  className="input-field"
                />
                <button
                  type="button"
                  onClick={handleSaveCustomBike}
                  className="btn-secondary shrink-0"
                  title="Save custom bike to database"
                >
                  <PlusCircle className="h-4 w-4" />
                  <span>Save</span>
                </button>
              </div>
            ) : (
              <div className="mt-2 space-y-2">
                <input
                  type="text"
                  value={bikeSearch}
                  onChange={(e) => setBikeSearch(e.target.value)}
                  placeholder="Filter bikes (Splendor, Pulsar, Apache, Classic 350...)"
                  className="input-field text-xs"
                />
                <select
                  value={selectedBikeName}
                  onChange={(e) => handleSelectBike(e.target.value)}
                  className="input-field"
                >
                  {filteredBikes.map((b) => (
                    <option key={b.id} value={b.model_name}>
                      {b.model_name} ({b.approx_mileage_kmpl} km/L approx.)
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>

          {/* Mileage Input */}
          <div>
            <label className="mb-1 block text-xs font-semibold">{t('bike.mileage')}</label>
            <input
              type="number"
              min="5"
              max="150"
              step="0.5"
              required
              value={mileage}
              onChange={(e) => setMileage(e.target.value)}
              className="input-field"
            />
            <p className="mt-1 flex items-start gap-1.5 text-[11px] text-[#738078]">
              <Info className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#24765A]" />
              <span>{t('bike.mileageHelper')}</span>
            </p>
          </div>

          {/* Locations */}
          <div className="grid gap-4 sm:grid-cols-2">
            <LocationAutocomplete
              label={t('common.source')}
              value={source}
              onChange={setSource}
              locations={locations}
              required={!manualDistance}
            />
            <LocationAutocomplete
              label={t('common.destination')}
              value={destination}
              onChange={setDestination}
              locations={locations}
              required={!manualDistance}
            />
          </div>

          {/* Manual Distance Override */}
          <div>
            <label className="mb-1 block text-xs font-semibold">
              {t('bike.manualDistance')} (optional override)
            </label>
            <input
              type="number"
              min="0.5"
              max="2000"
              step="0.1"
              value={manualDistance}
              onChange={(e) => setManualDistance(e.target.value)}
              placeholder="Leave empty to auto-calculate via OSRM road routing"
              className="input-field"
            />
          </div>

          {/* Petrol Price */}
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-semibold">Petrol City</label>
              <select
                value={petrolCity}
                onChange={(e) => handleSelectPetrolCity(e.target.value)}
                className="input-field"
              >
                {uniqueCities.map((p) => (
                  <option key={p.id} value={p.location_name}>
                    {p.location_name} ({p.state}) - ₹{p.price_per_litre}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">{t('bike.petrolPrice')}</label>
              <input
                type="number"
                min="10"
                max="300"
                step="0.01"
                required
                value={petrolPrice}
                onChange={(e) => {
                  setPetrolPrice(e.target.value);
                  setPetrolSourceLabel('User-entered manual rate');
                }}
                className="input-field"
              />
            </div>
          </div>

          {/* Round-trip checkbox */}
          <label className="flex cursor-pointer items-center gap-2.5 rounded-xl border border-slate-200 bg-[#F6F8F6] px-4 py-3 text-sm font-medium">
            <input
              type="checkbox"
              checked={isRoundTrip}
              onChange={(e) => setIsRoundTrip(e.target.checked)}
              className="h-4 w-4 rounded accent-[#123B32]"
            />
            <Repeat className="h-4 w-4 text-[#24765A]" />
            <span>{t('bike.roundTrip')}</span>
          </label>

          {error && (
            <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {toast && (
            <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm font-medium text-[#123B32]">
              {toast}
            </div>
          )}

          <div className="flex flex-wrap gap-3">
            <button type="submit" disabled={loading} className="btn-primary flex-1 py-3">
              <Calculator className="h-4 w-4" />
              <span>{loading ? t('common.loading') : t('bike.calculate')}</span>
            </button>
            <button
              type="button"
              disabled={loading}
              onClick={() => calculate(true)}
              className="btn-secondary py-3"
            >
              <Save className="h-4 w-4" />
              <span>Save to History</span>
            </button>
          </div>
        </form>

        {/* Results & Map */}
        <div className="space-y-6 lg:col-span-6">
          {result ? (
            <>
              <div className="card-surface p-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h2 className="text-lg font-bold text-[#123B32]">{result.bike_model_name}</h2>
                    <p className="text-xs text-[#738078]">
                      Mileage used: {result.mileage_kmpl} km/L · Petrol: ₹{result.petrol_price_per_litre}/L ({result.petrol_source_label})
                    </p>
                  </div>
                  <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-[#24765A]">
                    {result.distance_source === 'osrm_road_routing'
                      ? 'OSRM Road Route'
                      : result.distance_source === 'manual_input'
                      ? 'Manual Distance'
                      : 'Fallback Road Estimate'}
                  </span>
                </div>

                {result.distance_warning && (
                  <div className="mt-3 rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-800">
                    {result.distance_warning}
                  </div>
                )}

                <div className="mt-5 grid gap-4 sm:grid-cols-2">
                  <div className="rounded-2xl border border-slate-200 bg-[#F6F8F6] p-4">
                    <p className="text-xs font-bold uppercase tracking-wider text-[#738078]">
                      {t('bike.oneWaySummary')}
                    </p>
                    <p className="mt-2 text-2xl font-extrabold text-[#123B32]">
                      ₹{result.one_way_cost_inr.toFixed(2)}
                    </p>
                    <div className="mt-2 space-y-1 text-xs text-[#17221E]">
                      <p>Distance: <strong>{result.one_way_distance_km} km</strong></p>
                      <p>Fuel Required: <strong>{result.one_way_fuel_litres} L</strong></p>
                    </div>
                  </div>

                  <div className="rounded-2xl border border-emerald-200 bg-emerald-50/70 p-4">
                    <p className="text-xs font-bold uppercase tracking-wider text-[#24765A]">
                      {t('bike.roundTripSummary')}
                    </p>
                    <p className="mt-2 text-2xl font-extrabold text-[#123B32]">
                      ₹{result.round_trip_cost_inr.toFixed(2)}
                    </p>
                    <div className="mt-2 space-y-1 text-xs text-[#17221E]">
                      <p>Distance: <strong>{result.round_trip_distance_km} km</strong></p>
                      <p>Fuel Required: <strong>{result.round_trip_fuel_litres} L</strong></p>
                    </div>
                  </div>
                </div>

                <div className="mt-4 flex flex-wrap items-center justify-between gap-3 rounded-xl bg-[#123B32] p-4 text-white">
                  <div>
                    <p className="text-xs text-emerald-200">
                      Active Calculation ({result.is_round_trip ? 'Round-Trip' : 'One-Way'}) · Est. ~{result.estimated_duration_min} min
                    </p>
                    <p className="text-lg font-bold">
                      {result.active_fuel_litres} L petrol = ₹{result.active_cost_inr.toFixed(2)}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={handleLogPetrolExpense}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-[#A3D977] px-3.5 py-2 text-xs font-bold text-[#123B32] hover:bg-[#b5e48d]"
                  >
                    <Receipt className="h-4 w-4" />
                    <span>Log Petrol Expense</span>
                  </button>
                </div>

                <div className="mt-4 rounded-xl border border-slate-200 p-3 text-xs text-[#738078]">
                  <p className="font-semibold text-[#17221E]">Formulas Used:</p>
                  <p className="mt-1">
                    Fuel = {result.active_distance_km} km ÷ {result.mileage_kmpl} km/L ={' '}
                    <strong>{result.active_fuel_litres} L</strong>
                  </p>
                  <p>
                    Petrol Cost = {result.active_fuel_litres} L × ₹{result.petrol_price_per_litre} ={' '}
                    <strong>₹{result.active_cost_inr.toFixed(2)}</strong>
                  </p>
                </div>
              </div>

              {result.route_geometry?.length > 1 && (
                <div className="card-surface p-4">
                  <Suspense fallback={<div className="h-72 rounded-xl bg-slate-100" />}>
                    <RouteMap
                      geometry={result.route_geometry}
                      waypoints={[
                        { name: result.source, lat: result.route_geometry[0][0], lng: result.route_geometry[0][1], kind: 'start' },
                        {
                          name: result.destination,
                          lat: result.route_geometry[result.route_geometry.length - 1][0],
                          lng: result.route_geometry[result.route_geometry.length - 1][1],
                          kind: 'end',
                        },
                      ]}
                      transportType="bike"
                      heightClass="h-72"
                    />
                  </Suspense>
                </div>
              )}
            </>
          ) : (
            <div className="card-surface flex h-full min-h-[320px] flex-col items-center justify-center p-8 text-center">
              <Fuel className="h-12 w-12 text-[#24765A]/40" />
              <h3 className="mt-4 text-lg font-bold text-[#123B32]">Ready to Calculate Your Ride</h3>
              <p className="mt-2 max-w-md text-sm text-[#738078]">
                Select your bike, verify or customize its mileage, choose Hyderabad/Telangana/AP locations, and see exact one-way and round-trip petrol costs.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
