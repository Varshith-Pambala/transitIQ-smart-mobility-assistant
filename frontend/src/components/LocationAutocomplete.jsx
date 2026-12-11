import { useEffect, useMemo, useRef, useState } from 'react';
import { MapPin, TrainFront, Bus } from 'lucide-react';

export default function LocationAutocomplete({
  label,
  value,
  onChange,
  locations = [],
  placeholder = 'Search location...',
  required = false,
}) {
  const [open, setOpen] = useState(false);
  const wrapperRef = useRef(null);

  useEffect(() => {
    const onDocClick = (e) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const filtered = useMemo(() => {
    const q = (value || '').trim().toLowerCase();
    if (!q) return locations.slice(0, 10);
    return locations
      .filter(
        (loc) =>
          loc.name.toLowerCase().includes(q) ||
          loc.city.toLowerCase().includes(q) ||
          loc.state.toLowerCase().includes(q)
      )
      .slice(0, 10);
  }, [locations, value]);

  return (
    <div ref={wrapperRef} className="relative">
      {label && <label className="mb-1.5 block text-xs font-semibold text-[#17221E]">{label}</label>}
      <div className="relative">
        <MapPin className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#24765A]" />
        <input
          type="text"
          value={value}
          required={required}
          placeholder={placeholder}
          onFocus={() => setOpen(true)}
          onChange={(e) => {
            onChange(e.target.value);
            setOpen(true);
          }}
          className="input-field pl-9"
        />
      </div>

      {open && filtered.length > 0 && (
        <ul className="absolute z-30 mt-1.5 max-h-60 w-full overflow-y-auto rounded-xl border border-slate-200 bg-white py-1 shadow-lg">
          {filtered.map((loc) => (
            <li key={loc.id}>
              <button
                type="button"
                onClick={() => {
                  onChange(loc.name);
                  setOpen(false);
                }}
                className="flex w-full items-center justify-between px-3.5 py-2 text-left text-sm hover:bg-emerald-50"
              >
                <div>
                  <span className="font-medium text-[#17221E]">{loc.name}</span>
                  <span className="ml-2 text-xs text-[#738078]">
                    {loc.city}, {loc.state}
                  </span>
                </div>
                <div className="flex items-center gap-1">
                  {loc.is_metro_available && (
                    <span className="inline-flex items-center gap-0.5 rounded bg-rose-50 px-1.5 py-0.5 text-[10px] font-semibold text-rose-700">
                      <TrainFront className="h-3 w-3" /> Metro
                    </span>
                  )}
                  {loc.is_bus_available && (
                    <span className="inline-flex items-center gap-0.5 rounded bg-emerald-50 px-1.5 py-0.5 text-[10px] font-semibold text-[#24765A]">
                      <Bus className="h-3 w-3" /> Bus
                    </span>
                  )}
                </div>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
