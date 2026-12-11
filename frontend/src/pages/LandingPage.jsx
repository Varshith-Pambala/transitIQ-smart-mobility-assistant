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
import LocationAutocomplete from '../components/LocationAutocomplete';
import { locationAPI } from '../services/api';

export default function LandingPage() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [locations, setLocations] = useState([]);
  const [source, setSource] = useState('Kukatpally');
  const [destination, setDestination] = useState('HITEC City');

  useEffect(() => {
    locationAPI.list().then(setLocations).catch(() => {});
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    if (!source.trim() || !destination.trim()) return;
    navigate(`/planner?from=${encodeURIComponent(source)}&to=${encodeURIComponent(destination)}`);
  };

  return (
    <div>
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-[#123B32] via-[#194E42] to-[#24765A] py-16 text-white sm:py-20">
        <div className="mx-auto grid max-w-7xl items-center gap-10 px-4 sm:px-6 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <span className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3.5 py-1.5 text-xs font-semibold text-[#A3D977] backdrop-blur">
              <MapPin className="h-3.5 w-3.5" />
              {t('landing.heroBadge')}
            </span>
            <h1 className="mt-5 text-3xl font-extrabold leading-tight tracking-tight sm:text-5xl">
              {t('landing.heroTitle')}
            </h1>
            <p className="mt-4 max-w-2xl text-base leading-relaxed text-emerald-100/90 sm:text-lg">
              {t('landing.heroSubtitle')}
            </p>
            <div className="mt-7 flex flex-wrap gap-3">
              <Link
                to="/planner"
                className="inline-flex items-center gap-2 rounded-xl bg-[#A3D977] px-5 py-3 text-sm font-bold text-[#123B32] shadow-sm transition hover:bg-[#b5e48d]"
              >
                <span>{t('landing.ctaStart')}</span>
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
          </div>

          {/* Quick Journey Search Card */}
          <div className="lg:col-span-5">
            <form
              onSubmit={handleSearch}
              className="rounded-2xl bg-white p-6 text-[#17221E] shadow-xl"
            >
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-bold text-[#123B32]">{t('dashboard.quickSearch')}</h2>
                <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-[11px] font-semibold text-[#24765A]">
                  Metro · Bus · Bike
                </span>
              </div>
              <div className="mt-4 space-y-3.5">
                <LocationAutocomplete
                  label={t('common.source')}
                  value={source}
                  onChange={setSource}
                  locations={locations}
                  placeholder={t('landing.fromPlaceholder')}
                  required
                />
                <LocationAutocomplete
                  label={t('common.destination')}
                  value={destination}
                  onChange={setDestination}
                  locations={locations}
                  placeholder={t('landing.toPlaceholder')}
                  required
                />
                <button type="submit" className="btn-primary w-full py-3">
                  <Compass className="h-4 w-4" />
                  <span>{t('landing.searchNow')}</span>
                </button>
              </div>
              <p className="mt-3 text-xs text-[#738078]">
                Try: Kukatpally → HITEC City, Miyapur → LB Nagar, Secunderabad → Gachibowli, or Hyderabad → Vijayawada.
              </p>
            </form>
          </div>
        </div>
      </section>

      {/* Three Transport Cards */}
      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6">
        <div className="grid gap-6 md:grid-cols-3">
          <div className="card-surface p-6">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-rose-50 text-rose-700">
              <TrainFront className="h-6 w-6" />
            </div>
            <h3 className="mt-4 text-lg font-bold text-[#123B32]">{t('transport.metro')}</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#738078]">
              Curated Red, Blue, and Green Line station routing with interchanges at Ameerpet, Parade Ground, and MG Bus Station.
            </p>
          </div>

          <div className="card-surface p-6">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-emerald-50 text-[#24765A]">
              <Bus className="h-6 w-6" />
            </div>
            <h3 className="mt-4 text-lg font-bold text-[#123B32]">{t('transport.bus')}</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#738078]">
              Direct, 1-transfer, and combined Metro+Bus curated TSRTC/APSRTC corridors across Hyderabad and intercity Telangana/AP hubs.
            </p>
          </div>

          <div className="card-surface p-6">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-lime-100 text-[#123B32]">
              <Bike className="h-6 w-6" />
            </div>
            <h3 className="mt-4 text-lg font-bold text-[#123B32]">{t('transport.bike')}</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#738078]">
              Real OSRM road-distance routing paired with your bike's actual mileage and local petrol price for one-way and round-trip costs.
            </p>
          </div>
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
              Transparent commute estimates, fuel planning, and personal budget controls in one place.
            </p>
          </div>

          <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {[
              {
                icon: Fuel,
                title: 'Bike Petrol Calculator',
                desc: 'Select from popular commuter bikes or add your own custom bike with editable mileage.',
              },
              {
                icon: Wallet,
                title: t('landing.budgetIntroTitle'),
                desc: 'Set daily and monthly limits, track metro/bus/bike expenses, and get threshold alerts.',
              },
              {
                icon: Globe,
                title: t('landing.langIntroTitle'),
                desc: 'Full support for English, Telugu (తెలుగు), and Hindi (हिन्दी) with saved user preference.',
              },
              {
                icon: ShieldCheck,
                title: 'Honest & Transparent Data',
                desc: 'Clearly labels curated estimates vs OSRM road distances vs user-provided petrol prices.',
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
                ['1. Choose Locations', 'Pick any verified Hyderabad hub, Telangana district, or Andhra Pradesh city.'],
                ['2. Compare Modes', 'View distance, duration, transfers, and fare/petrol cost side-by-side on the map.'],
                ['3. Track Budget', 'Log journeys or fuel expenses to monitor your daily and monthly spending charts.'],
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

      {/* Regional Coverage */}
      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6">
        <div className="card-surface grid items-center gap-8 p-8 md:grid-cols-2">
          <div>
            <h2 className="text-2xl font-extrabold text-[#123B32]">{t('landing.coverageTitle')}</h2>
            <p className="mt-3 text-sm leading-relaxed text-[#738078]">
              Focused on Hyderabad Metro & TSRTC corridors (Kukatpally, Miyapur, Ameerpet, SR Nagar, HITEC City, Gachibowli, Secunderabad, Paradise, LB Nagar) plus regional Telangana and Andhra Pradesh cities.
            </p>
            <div className="mt-5 grid grid-cols-2 gap-2.5 text-sm">
              {['Hyderabad & Metro Hubs', 'Warangal & Hanamkonda', 'Karimnagar & Nizamabad', 'Vijayawada & Guntur', 'Visakhapatnam & Kakinada', 'Tirupati & Nellore'].map((place) => (
                <div key={place} className="flex items-center gap-2 text-[#17221E]">
                  <CheckCircle2 className="h-4 w-4 text-[#24765A]" />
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
