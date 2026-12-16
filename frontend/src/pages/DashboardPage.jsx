import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  ArcElement,
  Chart as ChartJS,
  Legend,
  Tooltip,
} from 'chart.js';
import { Doughnut } from 'react-chartjs-2';
import {
  ArrowRight,
  Compass,
  Heart,
  History,
  TrendingUp,
  Wallet,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import LocationPickerInput from '../components/LocationPickerInput';
import { budgetAPI, favouritesAPI, historyAPI, locationAPI } from '../services/api';

ChartJS.register(ArcElement, Tooltip, Legend);

export default function DashboardPage() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [summary, setSummary] = useState(null);
  const [recentHistory, setRecentHistory] = useState([]);
  const [favourites, setFavourites] = useState([]);
  const [locations, setLocations] = useState([]);
  const [sourcePlace, setSourcePlace] = useState({ name: 'Kukatpally', latitude: 17.4849, longitude: 78.4138 });
  const [destPlace, setDestPlace] = useState({ name: 'HITEC City', latitude: 17.4435, longitude: 78.3772 });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      budgetAPI.summary().catch(() => null),
      historyAPI.list().catch(() => []),
      favouritesAPI.list().catch(() => []),
      locationAPI.list().catch(() => []),
    ]).then(([sumData, histData, favData, locData]) => {
      setSummary(sumData);
      setRecentHistory((histData || []).slice(0, 5));
      setFavourites((favData || []).slice(0, 5));
      setLocations(locData || []);
      setLoading(false);
    });
  }, []);

  const handleQuickSearch = (e) => {
    e.preventDefault();
    if (!sourcePlace?.name || !destPlace?.name) return;
    const params = new URLSearchParams({ from: sourcePlace.name, to: destPlace.name });
    if (sourcePlace.latitude != null) {
      params.set('slat', String(sourcePlace.latitude));
      params.set('slng', String(sourcePlace.longitude));
    }
    if (destPlace.latitude != null) {
      params.set('dlat', String(destPlace.latitude));
      params.set('dlng', String(destPlace.longitude));
    }
    navigate(`/planner?${params.toString()}`);
  };

  const breakdown = summary?.breakdown_by_mode || { metro: 0, bus: 0, bike: 0 };
  const hasSpend = breakdown.metro + breakdown.bus + breakdown.bike > 0;

  const chartData = {
    labels: [t('transport.metro'), t('transport.bus'), t('transport.bike')],
    datasets: [
      {
        data: hasSpend ? [breakdown.metro, breakdown.bus, breakdown.bike] : [1, 1, 1],
        backgroundColor: hasSpend
          ? ['#D32F2F', '#24765A', '#123B32']
          : ['#E2E8F0', '#CBD5E1', '#94A3B8'],
        borderWidth: 0,
      },
    ],
  };

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="h-9 w-9 animate-spin rounded-full border-4 border-[#123B32] border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-extrabold text-[#123B32]">
            {t('dashboard.welcome')}, {user?.full_name}
          </h1>
          <p className="text-sm text-[#738078]">
            {user?.home_city} · Overview of your daily & monthly mobility expenses
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link to="/planner" className="btn-primary">
            <Compass className="h-4 w-4" />
            <span>{t('nav.planner')}</span>
          </Link>
          <Link to="/bike-planner" className="btn-secondary">
            <span>{t('nav.bike')}</span>
          </Link>
        </div>
      </div>

      {/* Budget Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="card-surface p-5">
          <div className="flex items-center justify-between text-xs font-semibold text-[#738078]">
            <span>{t('dashboard.dailySpend')}</span>
            <Wallet className="h-4 w-4 text-[#24765A]" />
          </div>
          <p className="mt-2 text-2xl font-extrabold text-[#123B32]">
            ₹{(summary?.today_spent_inr ?? 0).toFixed(2)}
          </p>
          <p className="mt-1 text-xs text-[#738078]">
            Limit: ₹{(summary?.daily_limit_inr ?? 0).toFixed(0)} ({summary?.daily_utilization_pct ?? 0}%)
          </p>
        </div>

        <div className="card-surface p-5">
          <div className="flex items-center justify-between text-xs font-semibold text-[#738078]">
            <span>{t('dashboard.monthlySpend')}</span>
            <TrendingUp className="h-4 w-4 text-[#24765A]" />
          </div>
          <p className="mt-2 text-2xl font-extrabold text-[#123B32]">
            ₹{(summary?.month_spent_inr ?? 0).toFixed(2)}
          </p>
          <p className="mt-1 text-xs text-[#738078]">
            Limit: ₹{(summary?.monthly_limit_inr ?? 0).toFixed(0)} ({summary?.monthly_utilization_pct ?? 0}%)
          </p>
        </div>

        <div className="card-surface p-5">
          <div className="flex items-center justify-between text-xs font-semibold text-[#738078]">
            <span>{t('dashboard.remainingBudget')}</span>
            <Wallet className="h-4 w-4 text-[#123B32]" />
          </div>
          <p
            className={`mt-2 text-2xl font-extrabold ${
              (summary?.monthly_remaining_inr ?? 0) < 0 ? 'text-rose-600' : 'text-[#24765A]'
            }`}
          >
            ₹{(summary?.monthly_remaining_inr ?? 0).toFixed(2)}
          </p>
          <Link to="/budget" className="mt-1 inline-flex items-center gap-1 text-xs font-semibold text-[#24765A] hover:underline">
            Manage Budget <ArrowRight className="h-3 w-3" />
          </Link>
        </div>
      </div>

      {/* Quick Search & Transport Usage Breakdown */}
      <div className="grid gap-6 lg:grid-cols-12">
        <form onSubmit={handleQuickSearch} className="card-surface p-6 lg:col-span-7">
          <h2 className="text-lg font-bold text-[#123B32]">{t('dashboard.quickSearch')}</h2>
          <p className="mt-1 text-xs text-[#738078]">
            Compare Metro, TSRTC/APSRTC Bus, and Bike routes instantly.
          </p>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <LocationPickerInput
              label={t('common.source')}
              value={sourcePlace}
              onSelectPlace={setSourcePlace}
              onClear={() => setSourcePlace({ name: '', latitude: null, longitude: null })}
              allowCurrentLocation={true}
              localLocations={locations}
              required
            />
            <LocationPickerInput
              label={t('common.destination')}
              value={destPlace}
              onSelectPlace={setDestPlace}
              onClear={() => setDestPlace({ name: '', latitude: null, longitude: null })}
              localLocations={locations}
              required
            />
          </div>
          <button type="submit" className="btn-primary mt-4">
            <Compass className="h-4 w-4" />
            <span>{t('landing.searchNow')}</span>
          </button>
        </form>

        <div className="card-surface flex flex-col items-center justify-center p-6 lg:col-span-5">
          <h2 className="self-start text-lg font-bold text-[#123B32]">
            {t('dashboard.modeBreakdown')}
          </h2>
          <div className="mt-3 h-48 w-48">
            <Doughnut
              data={chartData}
              options={{
                maintainAspectRatio: false,
                plugins: { legend: { position: 'bottom' } },
              }}
            />
          </div>
          {!hasSpend && (
            <p className="mt-2 text-xs text-[#738078]">
              Record an expense in Budget Manager to visualize your mode split.
            </p>
          )}
        </div>
      </div>

      {/* Recent Journeys & Favourites */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card-surface p-6">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-lg font-bold text-[#123B32]">
              <History className="h-5 w-5 text-[#24765A]" />
              <span>{t('dashboard.recentJourneys')}</span>
            </h2>
            <Link to="/history" className="text-xs font-semibold text-[#24765A] hover:underline">
              View All
            </Link>
          </div>
          {recentHistory.length === 0 ? (
            <p className="mt-4 text-sm text-[#738078]">{t('common.noData')}</p>
          ) : (
            <ul className="mt-4 divide-y divide-slate-100">
              {recentHistory.map((item) => (
                <li key={item.id} className="flex items-center justify-between py-3 text-sm">
                  <div>
                    <p className="font-semibold text-[#17221E]">
                      {item.source} → {item.destination}
                    </p>
                    <p className="text-xs text-[#738078]">
                      {item.transport_type.toUpperCase()} · {item.distance_km} km · {item.journey_date}
                    </p>
                  </div>
                  <span className="font-bold text-[#123B32]">₹{item.estimated_cost_inr.toFixed(2)}</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="card-surface p-6">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-lg font-bold text-[#123B32]">
              <Heart className="h-5 w-5 text-rose-600" />
              <span>{t('dashboard.favouriteRoutes')}</span>
            </h2>
            <Link to="/favourites" className="text-xs font-semibold text-[#24765A] hover:underline">
              Manage
            </Link>
          </div>
          {favourites.length === 0 ? (
            <p className="mt-4 text-sm text-[#738078]">{t('common.noData')}</p>
          ) : (
            <ul className="mt-4 divide-y divide-slate-100">
              {favourites.map((fav) => (
                <li key={fav.id} className="flex items-center justify-between py-3 text-sm">
                  <div>
                    <p className="font-semibold text-[#17221E]">{fav.label || `${fav.source} → ${fav.destination}`}</p>
                    <p className="text-xs text-[#738078]">
                      {fav.source} → {fav.destination} ({fav.preferred_transport})
                    </p>
                  </div>
                  <Link
                    to={`/planner?from=${encodeURIComponent(fav.source)}&to=${encodeURIComponent(fav.destination)}`}
                    className="rounded-lg bg-emerald-50 px-3 py-1.5 text-xs font-semibold text-[#123B32] hover:bg-emerald-100"
                  >
                    Compare
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
