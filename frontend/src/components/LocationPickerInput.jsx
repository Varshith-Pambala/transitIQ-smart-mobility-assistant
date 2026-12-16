import { useEffect, useRef, useState } from 'react';
import {
  Bus,
  Crosshair,
  Globe2,
  Loader2,
  MapPin,
  MousePointerClick,
  TrainFront,
  X,
} from 'lucide-react';
import { geocodeAPI } from '../services/api';

/**
 * 3-Method Global Location Picker:
 * 1) Debounced global place search (Nominatim/Photon + curated local hubs)
 * 2) "Use My Current Location" (browser geolocation permission + reverse geocoding)
 * 3) "Select on Map" toggle (synchronizes with Leaflet map clicks)
 */
export default function LocationPickerInput({
  label,
  value,
  onSelectPlace,
  onClear,
  onToggleMapPick,
  isMapPickActive = false,
  mapPickButtonLabel = 'Select on Map',
  allowCurrentLocation = false,
  localLocations = [],
  placeholder = 'Search any city, street, station, or landmark worldwide...',
  required = false,
}) {
  const [inputText, setInputText] = useState(value?.name || '');
  const [results, setResults] = useState([]);
  const [open, setOpen] = useState(false);
  const [searching, setSearching] = useState(false);
  const [locatingGps, setLocatingGps] = useState(false);
  const [helperError, setHelperError] = useState('');
  const [attribution, setAttribution] = useState('');
  const wrapperRef = useRef(null);
  const debounceRef = useRef(null);

  useEffect(() => {
    setInputText(value?.name || '');
  }, [value?.name]);

  useEffect(() => {
    const onDocClick = (e) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const showLocalDefaults = () => {
    const defaults = localLocations.slice(0, 6).map((loc) => ({
      id: `local-${loc.id}`,
      name: loc.name,
      display_name: `${loc.name}, ${loc.city}, ${loc.state}`,
      city: loc.city,
      state: loc.state,
      country: 'India',
      latitude: loc.latitude,
      longitude: loc.longitude,
      is_metro_available: loc.is_metro_available,
      is_bus_available: loc.is_bus_available,
      source: 'local_transit_hub',
    }));
    setResults(defaults);
  };

  const handleInputChange = (text) => {
    setInputText(text);
    setHelperError('');
    onSelectPlace({
      name: text,
      display_name: text,
      city: '',
      state: '',
      country: '',
      latitude: null,
      longitude: null,
      source: 'manual_text',
    });

    if (debounceRef.current) clearTimeout(debounceRef.current);

    if (!text.trim()) {
      showLocalDefaults();
      setOpen(true);
      return;
    }
    if (text.trim().length < 2) {
      return;
    }

    setOpen(true);
    setSearching(true);
    debounceRef.current = setTimeout(async () => {
      try {
        const res = await geocodeAPI.search(text.trim(), 8);
        setResults(res.results || []);
        setAttribution(res.attribution || '');
        if (res.warning) setHelperError(res.warning);
      } catch (err) {
        setHelperError(err.message);
      } finally {
        setSearching(false);
      }
    }, 350);
  };

  const handleChooseSuggestion = (item) => {
    setInputText(item.name);
    setOpen(false);
    setHelperError('');
    onSelectPlace({
      name: item.name,
      display_name: item.display_name || item.name,
      city: item.city || '',
      state: item.state || '',
      country: item.country || '',
      latitude: item.latitude,
      longitude: item.longitude,
      source: item.source || 'search_suggestion',
    });
  };

  const handleUseCurrentLocation = () => {
    setHelperError('');
    if (!navigator.geolocation) {
      setHelperError('Geolocation is not supported by this browser. Enter a location manually or select on the map.');
      return;
    }
    setLocatingGps(true);
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const { latitude, longitude } = pos.coords;
          const rev = await geocodeAPI.reverse(latitude, longitude);
          setInputText(rev.name);
          setOpen(false);
          onSelectPlace({
            name: rev.name,
            display_name: rev.display_name,
            city: rev.city || '',
            state: rev.state || '',
            country: rev.country || '',
            latitude: rev.latitude,
            longitude: rev.longitude,
            source: 'browser_gps',
          });
        } catch (err) {
          setHelperError(err.message);
        } finally {
          setLocatingGps(false);
        }
      },
      (geoErr) => {
        setLocatingGps(false);
        if (geoErr.code === geoErr.PERMISSION_DENIED) {
          setHelperError(
            'Location permission was denied. You can type any place name above or click "Select on Map".'
          );
        } else {
          setHelperError(
            'Unable to retrieve your GPS coordinates right now. Please enter a location manually or pick on the map.'
          );
        }
      },
      { enableHighAccuracy: true, timeout: 10000 }
    );
  };

  return (
    <div ref={wrapperRef} className="relative space-y-2">
      {label && (
        <div className="flex items-center justify-between">
          <label className="block text-xs font-semibold text-[#17221E]">{label}</label>
          {value?.latitude != null && value?.longitude != null && (
            <span className="text-[10px] font-medium text-[#24765A]">
              {value.latitude.toFixed(4)}, {value.longitude.toFixed(4)}
            </span>
          )}
        </div>
      )}

      <div className="relative">
        <MapPin className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#24765A]" />
        <input
          type="text"
          value={inputText}
          required={required}
          placeholder={placeholder}
          onFocus={() => {
            if (!inputText.trim() && results.length === 0) showLocalDefaults();
            setOpen(true);
          }}
          onChange={(e) => handleInputChange(e.target.value)}
          className="input-field pl-9 pr-9"
        />
        {searching ? (
          <Loader2 className="absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 animate-spin text-[#24765A]" />
        ) : inputText ? (
          <button
            type="button"
            aria-label="Clear location"
            onClick={() => {
              setInputText('');
              setResults([]);
              setHelperError('');
              if (onClear) onClear();
            }}
            className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded p-0.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        ) : null}
      </div>

      {/* Method 2 & Method 3 Action Buttons */}
      <div className="flex flex-wrap gap-1.5">
        {allowCurrentLocation && (
          <button
            type="button"
            onClick={handleUseCurrentLocation}
            disabled={locatingGps}
            className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-900/15 bg-emerald-50/70 px-2.5 py-1 text-[11px] font-semibold text-[#123B32] transition hover:bg-emerald-100 disabled:opacity-50"
          >
            {locatingGps ? (
              <Loader2 className="h-3 w-3 animate-spin" />
            ) : (
              <Crosshair className="h-3 w-3 text-[#24765A]" />
            )}
            <span>{locatingGps ? 'Locating...' : 'Use My Current Location'}</span>
          </button>
        )}

        {onToggleMapPick && (
          <button
            type="button"
            onClick={onToggleMapPick}
            className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-[11px] font-semibold transition ${
              isMapPickActive
                ? 'bg-[#123B32] text-[#A3D977] ring-2 ring-[#A3D977]/60'
                : 'border border-slate-200 bg-white text-[#17221E] hover:bg-slate-50'
            }`}
          >
            <MousePointerClick className="h-3 w-3" />
            <span>{isMapPickActive ? 'Click on Map Now...' : mapPickButtonLabel}</span>
          </button>
        )}
      </div>

      {helperError && (
        <p className="rounded-lg border border-amber-200 bg-amber-50 px-2.5 py-1.5 text-[11px] text-amber-900">
          {helperError}
        </p>
      )}

      {open && results.length > 0 && (
        <div className="absolute z-40 mt-1 w-full overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xl">
          <ul className="max-h-64 overflow-y-auto py-1">
            {results.map((item) => (
              <li key={item.id}>
                <button
                  type="button"
                  onClick={() => handleChooseSuggestion(item)}
                  className="flex w-full items-start justify-between gap-2 px-3.5 py-2 text-left text-xs hover:bg-emerald-50"
                >
                  <div className="min-w-0 flex-1">
                    <p className="truncate font-semibold text-[#17221E]">{item.name}</p>
                    <p className="truncate text-[11px] text-[#738078]">{item.display_name}</p>
                  </div>
                  <div className="flex shrink-0 items-center gap-1 pt-0.5">
                    {item.is_metro_available && (
                      <span className="inline-flex items-center gap-0.5 rounded bg-rose-50 px-1.5 py-0.5 text-[10px] font-semibold text-rose-700">
                        <TrainFront className="h-2.5 w-2.5" /> Metro
                      </span>
                    )}
                    {item.is_bus_available && (
                      <span className="inline-flex items-center gap-0.5 rounded bg-emerald-50 px-1.5 py-0.5 text-[10px] font-semibold text-[#24765A]">
                        <Bus className="h-2.5 w-2.5" /> Bus
                      </span>
                    )}
                    {!item.is_metro_available && !item.is_bus_available && (
                      <span className="inline-flex items-center gap-0.5 rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-medium text-slate-600">
                        <Globe2 className="h-2.5 w-2.5" /> Global
                      </span>
                    )}
                  </div>
                </button>
              </li>
            ))}
          </ul>
          {attribution && (
            <div className="border-t border-slate-100 bg-slate-50 px-3 py-1 text-[10px] text-[#738078]">
              {attribution}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
