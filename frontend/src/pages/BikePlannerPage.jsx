import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { useTranslation } from 'react-i18next';
import {
  AlertCircle,
  ArrowLeftRight,
  Bike,
  Calculator,
  Fuel,
  Info,
  PlusCircle,
  Receipt,
  Repeat,
  Save,
  Users,
} from 'lucide-react';
import LocationPickerInput from '../components/LocationPickerInput';
import { useAuth } from '../context/AuthContext';
import { bikeAPI, expenseAPI, geocodeAPI, locationAPI, petrolAPI } from '../services/api';

const RouteMap = lazy(() => import('../components/RouteMap'));

export default function BikePlannerPage() {
  const { t } = useTranslation();
  const { isAuthenticated, user } = useAuth();

  const [locations, setLocations] = useState([]);
  const [bikes, setBikes] = useState([]);

  const [bikeSearch, setBikeSearch] = useState('');
  const [selectedBikeName, setSelectedBikeName] = useState(
    user?.preferences?.preferred_bike_model || 'Hero Splendor Plus'
  );
  const [customBikeBrand, setCustomBikeBrand] = useState('');
  const [customBikeName, setCustomBikeName] = useState('');
  const [useCustomBike, setUseCustomBike] = useState(false);

  const [fuelType, setFuelType] = useState('Petrol');
  const [riderCount, setRiderCount] = useState(1);
  const [mileage, setMileage] = useState(user?.preferences?.default_mileage_kmpl || 40);

  const [sourcePlace, setSourcePlace] = useState({
    name: 'Kukatpally',
    city: 'Hyderabad',
    state: 'Telangana',
    latitude: 17.4849,
    longitude: 78.4138,
  });
  const [destPlace, setDestPlace] = useState({
    name: 'HITEC City',
    city: 'Hyderabad',
    state: 'Telangana',
    latitude: 17.4435,
    longitude: 78.3772,
  });
  const [pickMode, setPickMode] = useState(null);
  const [manualDistance, setManualDistance] = useState('');

  const [petrolPrice, setPetrolPrice] = useState(user?.preferences?.preferred_petrol_price || 107.41);
  const [petrolMeta, setPetrolMeta] = useState(null);
  const [petrolEdited, setPetrolEdited] = useState(false);
  const [isRoundTrip, setIsRoundTrip] = useState(false);

  const [result, setResult] = useState(null);
  const [selectedAltIdx, setSelectedAltIdx] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  useEffect(() => {
    Promise.all([
      locationAPI.list().catch(() => []),
      bikeAPI.models().catch(() => []),
    ]).then(([locs, bikeList]) => {
      setLocations(locs);
      setBikes(bikeList);
    });
  }, []);

  // Automatically resolve city petrol price when starting location changes
  useEffect(() => {
    const city = sourcePlace?.city || sourcePlace?.name;
    if (!city || petrolEdited) return;
    petrolAPI
      .byCity(city, sourcePlace?.state || '')
      .then((info) => {
        setPetrolPrice(info.price_per_litre);
        setPetrolMeta(info);
      })
      .catch(() => {});
  }, [sourcePlace?.city, sourcePlace?.state, sourcePlace?.name, petrolEdited]);

  const filteredBikes = useMemo(() => {
    const q = bikeSearch.trim().toLowerCase();
    if (!q) return bikes;
    return bikes.filter(
      (b) => b.model_name.toLowerCase().includes(q) || b.brand.toLowerCase().includes(q)
    );
  }, [bikes, bikeSearch]);

  const selectedBikeObj = useMemo(
    () => bikes.find((b) => b.model_name === selectedBikeName),
    [bikes, selectedBikeName]
  );

  const handleSelectBike = (modelName) => {
    setSelectedBikeName(modelName);
    setUseCustomBike(false);
    const found = bikes.find((b) => b.model_name === modelName);
    if (found) {
      setMileage(found.approx_mileage_kmpl);
      setFuelType(found.fuel_type || 'Petrol');
    }
  };

  const handleMapClick = async (lat, lng) => {
    if (!pickMode) return;
    setError('');
    try {
      const rev = await geocodeAPI.reverse(lat, lng);
      const resolved = {
        name: rev.name,
        display_name: rev.display_name,
        city: rev.city || '',
        state: rev.state || '',
        country: rev.country || '',
        latitude: rev.latitude,
        longitude: rev.longitude,
        source: 'map_click',
      };
      if (pickMode === 'source') {
        setSourcePlace(resolved);
        setPetrolEdited(false);
      } else {
        setDestPlace(resolved);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setPickMode(null);
    }
  };

  const handleSwap = () => {
    const prev = sourcePlace;
    setSourcePlace(destPlace);
    setDestPlace(prev);
    setPetrolEdited(false);
  };

  const handleSaveCustomBike = async () => {
    if (!isAuthenticated) {
      setError(t('common.loginRequired'));
      return;
    }
    if (!customBikeName.trim()) return;
    try {
      const created = await bikeAPI.createModel({
        brand: customBikeBrand.trim() || 'Custom',
        model_name: customBikeName.trim(),
        fuel_type: fuelType,
        max_riders: 2,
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
    setPickMode(null);
    try {
      const activeBikeName =
        useCustomBike && customBikeName.trim()
          ? `${customBikeBrand ? customBikeBrand.trim() + ' ' : ''}${customBikeName.trim()}`
          : selectedBikeName;

      const payload = {
        source: manualDistance ? sourcePlace.name || 'Manual Start' : sourcePlace.name,
        destination: manualDistance ? destPlace.name || 'Manual End' : destPlace.name,
        source_lat: manualDistance ? null : sourcePlace.latitude,
        source_lng: manualDistance ? null : sourcePlace.longitude,
        dest_lat: manualDistance ? null : destPlace.latitude,
        dest_lng: manualDistance ? null : destPlace.longitude,
        distance_km: manualDistance ? Number(manualDistance) : null,
        bike_model_name: activeBikeName,
        fuel_type: fuelType,
        rider_count: Number(riderCount) || 1,
        mileage_kmpl: Number(mileage),
        petrol_price_per_litre: Number(petrolPrice),
        petrol_location: petrolMeta?.location_name || sourcePlace.city || sourcePlace.name || 'Custom',
        petrol_source_label: petrolEdited
          ? 'User-entered manual rate'
          : petrolMeta?.freshness_label || 'Configurable fallback estimate',
        is_round_trip: isRoundTrip,
        save_to_history: saveToHistory,
      };
      const data = await bikeAPI.calculate(payload);
      setResult(data);
      setSelectedAltIdx(0);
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
    const activeRoute = result.alternative_routes?.[selectedAltIdx];
    const activeCost = activeRoute?.cost_inr ?? result.active_cost_inr;
    const activeDist = activeRoute?.distance_km ?? result.active_distance_km;
    const activeFuel = activeRoute?.fuel_litres ?? result.active_fuel_litres;

    try {
      await expenseAPI.create({
        transport_type: 'bike',
        amount_inr: activeCost,
        source: result.source,
        destination: result.destination,
        distance_km: activeDist,
        fuel_litres: activeFuel,
        petrol_price_per_litre: result.petrol_price_per_litre,
        mileage_used_kmpl: result.mileage_kmpl,
        notes: `${result.bike_model_name} (${result.rider_count} riders, ${result.is_round_trip ? 'Round-trip' : 'One-way'})`,
      });
      setToast(`Logged ₹${activeCost.toFixed(2)} petrol expense to Budget Manager.`);
    } catch (err) {
      setError(err.message);
    }
  };

  const activeAlt = result?.alternative_routes?.[selectedAltIdx];
  const mapGeometry = activeAlt?.geometry || result?.route_geometry || [];
  const mapDist = activeAlt?.distance_km ?? result?.active_distance_km ?? null;
  const mapDur = activeAlt?.duration_min ?? result?.estimated_duration_min ?? null;

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div>
        <h1 className="flex items-center gap-2.5 text-2xl font-extrabold text-[#123B32]">
          <Bike className="h-7 w-7 text-[#24765A]" />
          <span>{t('bike.title')}</span>
        </h1>
        <p className="mt-1 text-sm text-[#738078]">
          Plan bike journeys worldwide with 3-method location picking, OSRM road route comparison, city-based petrol pricing, and exact fuel math.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Left: Form */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            calculate(false);
          }}
          className="card-surface space-y-4 p-6 lg:col-span-5"
        >
          {/* Bike Selection */}
          <div>
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold text-[#17221E]">{t('bike.selectBike')}</label>
              <button
                type="button"
                onClick={() => setUseCustomBike((v) => !v)}
                className="text-xs font-semibold text-[#24765A] hover:underline"
              >
                {useCustomBike ? 'Choose from list' : '+ Custom Brand & Model'}
              </button>
            </div>

            {useCustomBike ? (
              <div className="mt-2 grid gap-2 sm:grid-cols-3">
                <input
                  type="text"
                  value={customBikeBrand}
                  onChange={(e) => setCustomBikeBrand(e.target.value)}
                  placeholder="Brand (e.g., Suzuki)"
                  className="input-field"
                />
                <input
                  type="text"
                  value={customBikeName}
                  onChange={(e) => setCustomBikeName(e.target.value)}
                  placeholder="Model (e.g., Access 125)"
                  className="input-field"
                />
                <button
                  type="button"
                  onClick={handleSaveCustomBike}
                  className="btn-secondary justify-center"
                >
                  <PlusCircle className="h-4 w-4" />
                  <span>Save Bike</span>
                </button>
              </div>
            ) : (
              <div className="mt-2 space-y-2">
                <input
                  type="text"
                  value={bikeSearch}
                  onChange={(e) => setBikeSearch(e.target.value)}
                  placeholder="Search brand or model (Hero, Honda, Pulsar, Apache, Classic 350...)"
                  className="input-field text-xs"
                />
                <select
                  value={selectedBikeName}
                  onChange={(e) => handleSelectBike(e.target.value)}
                  className="input-field"
                >
                  {filteredBikes.map((b) => (
                    <option key={b.id} value={b.model_name}>
                      {b.brand} — {b.model_name} ({b.approx_mileage_kmpl} km/L approx.)
                    </option>
                  ))}
                </select>
                {selectedBikeObj && (
                  <p className="text-[11px] text-[#738078]">
                    Brand: <strong>{selectedBikeObj.brand}</strong> · Fuel: <strong>{selectedBikeObj.fuel_type || 'Petrol'}</strong> · Legal capacity: max {selectedBikeObj.max_riders || 2} riders
                  </p>
                )}
              </div>
            )}
          </div>

          {/* Fuel Type, Riders, Mileage */}
          <div className="grid gap-3 sm:grid-cols-3">
            <div>
              <label className="mb-1 block text-xs font-semibold">Fuel Type</label>
              <select value={fuelType} onChange={(e) => setFuelType(e.target.value)} className="input-field">
                <option value="Petrol">Petrol</option>
                <option value="E20 Petrol">E20 Petrol</option>
                <option value="Petrol Hybrid">Petrol Hybrid</option>
              </select>
            </div>
            <div>
              <label className="mb-1 flex items-center gap-1 text-xs font-semibold">
                <Users className="h-3.5 w-3.5 text-[#24765A]" /> Riders (Max 2)
              </label>
              <select
                value={riderCount}
                onChange={(e) => setRiderCount(Number(e.target.value))}
                className="input-field"
              >
                <option value={1}>1 Rider (Solo)</option>
                <option value={2}>2 Riders (Rider + Pillion)</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">Mileage (km/L)</label>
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
            </div>
          </div>

          <p className="flex items-start gap-1.5 text-[11px] text-[#738078]">
            <Info className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#24765A]" />
            <span>{t('bike.mileageHelper')}</span>
          </p>

          {/* 3-Method Locations */}
          <div className="space-y-3 border-t border-slate-100 pt-3">
            <LocationPickerInput
              label={t('common.source')}
              value={sourcePlace}
              onSelectPlace={(p) => {
                setSourcePlace(p);
                setPetrolEdited(false);
              }}
              onClear={() => setSourcePlace({ name: '', latitude: null, longitude: null })}
              allowCurrentLocation={true}
              onToggleMapPick={() => setPickMode((m) => (m === 'source' ? null : 'source'))}
              isMapPickActive={pickMode === 'source'}
              mapPickButtonLabel="Select Starting Point on Map"
              localLocations={locations}
              required={!manualDistance}
            />

            <div className="flex justify-end">
              <button
                type="button"
                onClick={handleSwap}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-[#123B32] hover:bg-emerald-50"
              >
                <ArrowLeftRight className="h-3 w-3" />
                <span>Swap Start &amp; Destination</span>
              </button>
            </div>

            <LocationPickerInput
              label={t('common.destination')}
              value={destPlace}
              onSelectPlace={setDestPlace}
              onClear={() => setDestPlace({ name: '', latitude: null, longitude: null })}
              onToggleMapPick={() => setPickMode((m) => (m === 'destination' ? null : 'destination'))}
              isMapPickActive={pickMode === 'destination'}
              mapPickButtonLabel="Select Destination on Map"
              localLocations={locations}
              required={!manualDistance}
            />
          </div>

          {/* Custom Distance & Auto City Petrol */}
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-semibold">Custom Distance (km, optional)</label>
              <input
                type="number"
                min="0.5"
                max="5000"
                step="0.1"
                value={manualDistance}
                onChange={(e) => setManualDistance(e.target.value)}
                placeholder="Auto via OSRM"
                className="input-field"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">
                Petrol Price (₹/L) {petrolMeta?.location_name ? `· ${petrolMeta.location_name}` : ''}
              </label>
              <input
                type="number"
                min="10"
                max="300"
                step="0.01"
                required
                value={petrolPrice}
                onChange={(e) => {
                  setPetrolPrice(e.target.value);
                  setPetrolEdited(true);
                }}
                className="input-field"
              />
            </div>
          </div>

          {petrolMeta && (
            <div className="rounded-xl border border-slate-200 bg-[#F6F8F6] px-3 py-2 text-[11px] text-[#738078]">
              <span className="font-semibold text-[#17221E]">
                {petrolEdited ? 'Manual override active' : petrolMeta.freshness_label}
              </span>
              {petrolMeta.source_note && !petrolEdited && (
                <span className="block">{petrolMeta.source_note}</span>
              )}
            </div>
          )}

          {/* Round-trip checkbox */}
          <label className="flex cursor-pointer items-center gap-2.5 rounded-xl border border-slate-200 bg-[#F6F8F6] px-4 py-2.5 text-xs font-semibold">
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
            <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {toast && (
            <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs font-medium text-[#123B32]">
              {toast}
            </div>
          )}

          <div className="flex flex-wrap gap-3">
            <button type="submit" disabled={loading} className="btn-primary flex-1 py-2.5">
              <Calculator className="h-4 w-4" />
              <span>{loading ? t('common.loading') : t('bike.calculate')}</span>
            </button>
            <button
              type="button"
              disabled={loading}
              onClick={() => calculate(true)}
              className="btn-secondary py-2.5"
            >
              <Save className="h-4 w-4" />
              <span>Save</span>
            </button>
          </div>
        </form>

        {/* Right: Map + Results + Route Alternatives */}
        <div className="space-y-5 lg:col-span-7">
          {/* Interactive Map Always Visible for Map Selection + Route Display */}
          <div className="card-surface p-4">
            <Suspense fallback={<div className="h-80 rounded-xl bg-slate-100" />}>
              <RouteMap
                geometry={mapGeometry}
                alternativeRoutes={result?.alternative_routes || []}
                selectedAltIndex={selectedAltIdx}
                onSelectAltRoute={setSelectedAltIdx}
                startMarker={
                  sourcePlace?.latitude != null
                    ? { name: sourcePlace.name, lat: sourcePlace.latitude, lng: sourcePlace.longitude }
                    : null
                }
                endMarker={
                  destPlace?.latitude != null
                    ? { name: destPlace.name, lat: destPlace.latitude, lng: destPlace.longitude }
                    : null
                }
                transportType="bike"
                distanceKm={mapDist}
                durationMin={mapDur}
                traffic={result?.traffic || null}
                pickMode={pickMode}
                onMapClick={handleMapClick}
                heightClass="h-80 md:h-[380px]"
              />
            </Suspense>
          </div>

          {result ? (
            <div className="card-surface p-6">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-lg font-bold text-[#123B32]">
                    {result.bike_model_name} ({result.fuel_type})
                  </h2>
                  <p className="text-xs text-[#738078]">
                    {result.rider_count} {result.rider_count === 1 ? 'rider' : 'riders'} · Mileage: {result.mileage_kmpl} km/L · Petrol: ₹{result.petrol_price_per_litre}/L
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

              {/* Multiple OSRM Route Alternatives Comparison */}
              {result.alternative_routes?.length > 1 && (
                <div className="mt-4">
                  <p className="text-xs font-bold uppercase tracking-wider text-[#738078]">
                    Compare Road Routes ({result.alternative_routes.length} found)
                  </p>
                  <div className="mt-2 grid gap-2 sm:grid-cols-2">
                    {result.alternative_routes.map((alt, idx) => (
                      <button
                        key={alt.route_index}
                        type="button"
                        onClick={() => setSelectedAltIdx(idx)}
                        className={`rounded-xl border p-3 text-left text-xs transition ${
                          selectedAltIdx === idx
                            ? 'border-[#123B32] bg-emerald-50/70 ring-1 ring-[#123B32]'
                            : 'border-slate-200 bg-white hover:bg-slate-50'
                        }`}
                      >
                        <div className="flex justify-between font-bold text-[#123B32]">
                          <span>{alt.label}</span>
                          <span className="text-[#24765A]">₹{alt.cost_inr.toFixed(2)}</span>
                        </div>
                        <p className="mt-1 text-[#738078]">
                          {alt.distance_km} km · ~{alt.duration_min} min · {alt.fuel_litres} L
                        </p>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <div className="mt-4 grid gap-4 sm:grid-cols-2">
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
                    Selected Route ({result.is_round_trip ? 'Round-Trip' : 'One-Way'}) · Est. ~{mapDur} min
                  </p>
                  <p className="text-lg font-bold">
                    {activeAlt ? activeAlt.fuel_litres : result.active_fuel_litres} L petrol = ₹
                    {(activeAlt ? activeAlt.cost_inr : result.active_cost_inr).toFixed(2)}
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
            </div>
          ) : (
            <div className="card-surface flex items-center gap-4 p-5">
              <Fuel className="h-10 w-10 shrink-0 text-[#24765A]/60" />
              <div className="text-xs text-[#738078]">
                <p className="text-sm font-bold text-[#123B32]">Ready to Calculate Your Ride</p>
                <p className="mt-1">
                  Pick any start &amp; destination above (search, GPS, or click on the map), verify your bike&apos;s mileage, and click <strong>Calculate Fuel &amp; Expense</strong>.
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
