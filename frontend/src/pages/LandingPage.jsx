import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  ArrowRight,
  Bike,
  Bus,
  CheckCircle2,
  Compass,
  Fuel,
  Globe,
  MapPin,
  ShieldCheck,
  TrainFront,
  Wallet,
} from 'lucide-react';
import LocationPickerInput from '../components/LocationPickerInput';
import heroImage from '../assets/hyderabad-hero.jpg';
import { locationAPI } from '../services/api';

export default function LandingPage() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [locations, setLocations] = useState([]);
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

  useEffect(() => {
    locationAPI.list().then(setLocations).catch(() => {});
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    if (!sourcePlace?.name?.trim() || !destPlace?.name?.trim()) return;
    const params = new URLSearchParams({
      from: sourcePlace.name,
      to: destPlace.name,
    });
    if (sourcePlace.latitude != null && sourcePlace.longitude != null) {
      params.set('slat', String(sourcePlace.latitude));
      params.set('slng', String(sourcePlace.longitude));
    }
    if (destPlace.latitude != null && destPlace.longitude != null) {
      params.set('dlat', String(destPlace.latitude));
      params.set('dlng', String(destPlace.longitude));
    }
    navigate(`/planner?${params.toString()}`);
  };

  return (
    <div>
      {/* Hero Section with Realistic Hyderabad Smart Mobility Visual */}
      <section className="relative overflow-hidden bg-[#123B32] text-white">
        <div className="mx-auto grid max-w-7xl items-center gap-10 px-4 py-12 sm:px-6 lg:grid-cols-12 lg:py-16">
          <div className="lg:col-span-6">
            <span className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3.5 py-1.5 text-xs font-semibold text-[#A3D977]">
              <MapPin className="h-3.5 w-3.5" />
              <span>One Platform. Smarter Journeys.</span>
            </span>

            <h1 className="mt-5 text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
              TransitIQ
            </h1>
            <p className="mt-2 text-lg font-semibold text-[#A3D977] sm:text-xl">
              Smart Mobility &amp; Journey Assistant
            </p>
            <p className="mt-4 max-w-xl text-sm leading-relaxed text-emerald-100/90 sm:text-base">
              {t('landing.heroSubtitle')}
            </p>

            <div className="mt-6 flex flex-wrap gap-3">
              <Link
                to="/planner"
                className="inline-flex items-center gap-2 rounded-xl bg-[#A3D977] px-5 py-3 text-sm font-bold text-[#123B32] shadow-sm transition hover:bg-[#b5e48d]"
              >
                <span>Plan Your Journey</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/bike-planner"
                className="inline-flex items-center gap-2 rounded-xl border border-white/25 bg-white/10 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/20"
              >
                <Bike className="h-4 w-4 text-[#A3D977]" />
                <span>{t('landing.ctaBike')}</span>
              </Link>
            </div>

            {/* Quick Mode Links */}
            <div className="mt-6 flex flex-wrap gap-2 text-xs">
              <Link
                to="/metro"
                className="inline-flex items-center gap-1.5 rounded-lg bg-white/10 px-3 py-1.5 font-medium text-emerald-50 hover:bg-white/20"
              >
                <TrainFront className="h-3.5 w-3.5 text-rose-300" />
                <span>Hyderabad Metro</span>
              </Link>
              <Link
                to="/bus"
                className="inline-flex items-center gap-1.5 rounded-lg bg-white/10 px-3 py-1.5 font-medium text-emerald-50 hover:bg-white/20"
              >
                <Bus className="h-3.5 w-3.5 text-[#A3D977]" />
                <span>TSRTC Bus</span>
              </Link>
              <Link
                to="/petrol-prices"
                className="inline-flex items-center gap-1.5 rounded-lg bg-white/10 px-3 py-1.5 font-medium text-emerald-50 hover:bg-white/20"
              >
                <Fuel className="h-3.5 w-3.5 text-amber-300" />
                <span>City Petrol Rates</span>
              </Link>
            </div>
          </div>

          {/* Right Column: Realistic Hyderabad Metro + Bus + Helmeted Bike Rider Hero Image + Quick Search */}
          <div className="space-y-4 lg:col-span-6">
            <div className="overflow-hidden rounded-2xl border border-white/15 bg-black/20 shadow-2xl">
              <img
                src={heroImage}
                alt="Hyderabad Metro train on elevated viaduct, city bus, and helmeted commuter motorcycle rider on a modern urban road"
                className="h-56 w-full object-cover sm:h-72"
              />
              <div className="flex flex-wrap items-center justify-between gap-2 bg-[#0D2B24] px-4 py-2.5 text-[11px] text-emerald-100/90">
                <span className="font-semibold text-[#A3D977]">
                  Hyderabad Multi-Modal Corridor: Metro · TSRTC Bus · Personal Bike
                </span>
                <span>Global Map Search + GPS Enabled</span>
              </div>
            </div>

            <form
              onSubmit={handleSearch}
              className="rounded-2xl bg-white p-5 text-[#17221E] shadow-xl"
            >
              <div className="flex items-center justify-between">
                <h2 className="text-base font-bold text-[#123B32]">{t('dashboard.quickSearch')}</h2>
                <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-[#24765A]">
                  Search Worldwide or Local Hubs
                </span>
              </div>
              <div className="mt-3 grid gap-3 sm:grid-cols-2">
                <LocationPickerInput
                  label={t('common.source')}
                  value={sourcePlace}
                  onSelectPlace={setSourcePlace}
                  onClear={() => setSourcePlace({ name: '', latitude: null, longitude: null })}
                  allowCurrentLocation={true}
                  localLocations={locations}
                  placeholder={t('landing.fromPlaceholder')}
                  required
                />
                <LocationPickerInput
                  label={t('common.destination')}
                  value={destPlace}
                  onSelectPlace={setDestPlace}
                  onClear={() => setDestPlace({ name: '', latitude: null, longitude: null })}
                  localLocations={locations}
                  placeholder={t('landing.toPlaceholder')}
                  required
                />
              </div>
              <button type="submit" className="btn-primary mt-3.5 w-full py-2.5">
                <Compass className="h-4 w-4" />
                <span>{t('landing.searchNow')}</span>
              </button>
            </form>
          </div>
        </div>
      </section>

      {/* Three Transport Cards */}
      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6">
        <div className="grid gap-6 md:grid-cols-3">
          <Link to="/metro" className="card-surface group p-6 transition hover:border-[#24765A]/40">
            <div className="flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-rose-50 text-rose-700">
                <TrainFront className="h-6 w-6" />
              </div>
              <span className="text-xs font-semibold text-[#24765A] group-hover:underline">
                Open Metro Planner →
              </span>
            </div>
            <h3 className="mt-4 text-lg font-bold text-[#123B32]">{t('transport.metro')}</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#738078]">
              Complete Red, Blue, and Green Line station routing across 57+ stations with Ameerpet, Parade Ground, and MGBS interchanges and fare estimates.
            </p>
          </Link>

          <Link to="/bus" className="card-surface group p-6 transition hover:border-[#24765A]/40">
            <div className="flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-emerald-50 text-[#24765A]">
                <Bus className="h-6 w-6" />
              </div>
              <span className="text-xs font-semibold text-[#24765A] group-hover:underline">
                Open Bus Planner →
              </span>
            </div>
            <h3 className="mt-4 text-lg font-bold text-[#123B32]">{t('transport.bus')}</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#738078]">
              Curated TSRTC &amp; APSRTC routes (`10K`, `218D`, `127K`, `113M`, `Pushpak`) with stop markers, transfer info, and fare estimates.
            </p>
          </Link>

          <Link to="/bike-planner" className="card-surface group p-6 transition hover:border-[#24765A]/40">
            <div className="flex items-center justify-between">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-lime-100 text-[#123B32]">
                <Bike className="h-6 w-6" />
              </div>
              <span className="text-xs font-semibold text-[#24765A] group-hover:underline">
                Open Bike Planner →
              </span>
            </div>
            <h3 className="mt-4 text-lg font-bold text-[#123B32]">{t('transport.bike')}</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#738078]">
              Global OSRM road-distance routing with alternative routes, city-based petrol rates, custom bike mileage, and one-way/round-trip fuel expenses.
            </p>
          </Link>
        </div>
      </section>

      {/* Features Overview & How It Works */}
      <section className="border-y border-emerald-950/10 bg-white py-14">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="text-center">
            <h2 className="text-2xl font-extrabold text-[#123B32] sm:text-3xl">
              {t('landing.featuresTitle')}
            </h2>
            <p className="mt-2 text-sm text-[#738078]">
              Global map search, transparent commute estimates, fuel planning, and personal budget controls in one platform.
            </p>
          </div>

          <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {[
              {
                icon: Globe,
                title: 'Global Map & 3-Way Picker',
                desc: 'Search places worldwide via OpenStreetMap, use GPS current location, or click directly on the interactive map.',
              },
              {
                icon: Fuel,
                title: 'City Petrol & Bike Calculator',
                desc: 'Auto-fills city petrol fallback rates (editable), calculates fuel litres, and compares alternative road routes.',
              },
              {
                icon: Wallet,
                title: t('landing.budgetIntroTitle'),
                desc: 'Set daily and monthly limits, log metro/bus/bike expenses, and monitor Chart.js spending breakdowns.',
              },
              {
                icon: ShieldCheck,
                title: 'Verified vs Estimated Clarity',
                desc: 'Clearly labels curated transit estimates, OSRM road distances, and traffic availability without fabricating live data.',
              },
            ].map(({ icon: Icon, title, desc }) => (
              <div key={title} className="rounded-2xl border border-slate-200 bg-[#F6F8F6] p-5">
                <Icon className="h-6 w-6 text-[#24765A]" />
                <h3 className="mt-3 text-base font-bold text-[#123B32]">{title}</h3>
                <p className="mt-1.5 text-sm text-[#738078]">{desc}</p>
              </div>
            ))}
          </div>

          {/* How TransitIQ Works */}
          <div className="mt-14 rounded-2xl bg-[#123B32] p-8 text-white">
            <h3 className="text-xl font-bold text-[#A3D977]">{t('landing.howTitle')}</h3>
            <div className="mt-6 grid gap-6 md:grid-cols-3">
              {[
                ['1. Pick Start & Destination', 'Type any place worldwide, tap "Use My Current Location", or click directly on the map.'],
                ['2. Compare Metro, Bus & Bike', 'Inspect distance, duration, transfers, alternative bike routes, and petrol/fare cost side-by-side.'],
                ['3. Track Budgets in 3 Languages', 'Switch seamlessly between English, Telugu (తెలుగు), and Hindi (हिन्दी) and log daily travel expenses.'],
              ].map(([step, text]) => (
                <div key={step} className="rounded-xl bg-white/10 p-4">
                  <p className="font-bold text-white">{step}</p>
                  <p className="mt-1.5 text-sm text-emerald-100/85">{text}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* About & Regional Coverage Section */}
      <section id="about" className="mx-auto max-w-7xl px-4 py-14 sm:px-6">
        <div className="card-surface grid items-center gap-8 p-8 md:grid-cols-2">
          <div>
            <span className="inline-block rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-[#24765A]">
              About TransitIQ
            </span>
            <h2 className="mt-3 text-2xl font-extrabold text-[#123B32]">{t('landing.coverageTitle')}</h2>
            <p className="mt-3 text-sm leading-relaxed text-[#738078]">
              TransitIQ combines global OpenStreetMap geocoding and OSRM road routing with specialized support for Hyderabad Metro Rail, curated TSRTC/APSRTC corridors across Telangana and Andhra Pradesh, and personal two-wheeler expense management.
            </p>
            <div className="mt-5 grid grid-cols-2 gap-2.5 text-sm">
              {[
                'Global Place & Address Search',
                '57+ Hyderabad Metro Stations',
                'TSRTC & APSRTC Bus Corridors',
                'OSRM Alternative Road Routes',
                'English, తెలుగు & हिन्दी UI',
                'Daily & Monthly Budget Charts',
              ].map((place) => (
                <div key={place} className="flex items-center gap-2 text-[#17221E]">
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-[#24765A]" />
                  <span>{place}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-2xl bg-emerald-50 p-6">
            <h3 className="text-base font-bold text-[#123B32]">Sample Bike Petrol Calculation</h3>
            <p className="mt-2 text-sm text-[#738078]">
              Example (40 km/L editable baseline, ₹110/L petrol):
            </p>
            <div className="mt-4 space-y-2 rounded-xl bg-white p-4 text-sm shadow-sm">
              <div className="flex justify-between">
                <span className="text-[#738078]">Road Distance</span>
                <span className="font-semibold">20 km</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[#738078]">Fuel Required (20 / 40)</span>
                <span className="font-semibold">0.50 Litres</span>
              </div>
              <div className="flex justify-between border-t pt-2">
                <span className="font-semibold text-[#123B32]">Estimated Petrol Cost</span>
                <span className="font-bold text-[#24765A]">₹55.00</span>
              </div>
            </div>
            <Link to="/bike-planner" className="btn-primary mt-4 w-full">
              Open Bike Journey Planner
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
