import { Link } from 'react-router-dom';
import { Compass } from 'lucide-react';
import { useTranslation } from 'react-i18next';

export default function Footer() {
  const { t } = useTranslation();

  return (
    <footer className="mt-16 border-t border-emerald-950/10 bg-[#123B32] text-emerald-50">
      <div className="mx-auto grid max-w-7xl gap-8 px-4 py-12 sm:px-6 md:grid-cols-4">
        <div className="md:col-span-2">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#A3D977] text-[#123B32]">
              <Compass className="h-5 w-5" />
            </div>
            <span className="text-lg font-extrabold tracking-tight text-white">TransitIQ</span>
          </div>
          <p className="mt-3 max-w-md text-sm leading-relaxed text-emerald-100/80">
            {t('app.tagline')} — built for commuters in Hyderabad, Telangana, and Andhra Pradesh.
            Compare Metro, TSRTC/APSRTC buses, and personal bike fuel expenses transparently.
          </p>
          <p className="mt-3 text-xs text-emerald-200/70">
            Note: Metro & bus fares/durations use curated dataset estimates; road distances use OSRM routing when available; petrol prices can be entered manually.
          </p>
        </div>

        <div>
          <h3 className="text-xs font-bold uppercase tracking-wider text-[#A3D977]">Planning</h3>
          <ul className="mt-3 space-y-2 text-sm text-emerald-100/85">
            <li><Link to="/planner" className="hover:text-white">{t('nav.planner')}</Link></li>
            <li><Link to="/bike-planner" className="hover:text-white">{t('nav.bike')}</Link></li>
            <li><Link to="/petrol-prices" className="hover:text-white">{t('nav.petrol')}</Link></li>
          </ul>
        </div>

        <div>
          <h3 className="text-xs font-bold uppercase tracking-wider text-[#A3D977]">Account</h3>
          <ul className="mt-3 space-y-2 text-sm text-emerald-100/85">
            <li><Link to="/dashboard" className="hover:text-white">{t('nav.dashboard')}</Link></li>
            <li><Link to="/budget" className="hover:text-white">{t('nav.budget')}</Link></li>
            <li><Link to="/history" className="hover:text-white">{t('nav.history')}</Link></li>
            <li><Link to="/favourites" className="hover:text-white">{t('nav.favourites')}</Link></li>
          </ul>
        </div>
      </div>
      <div className="border-t border-white/10 py-4 text-center text-xs text-emerald-100/70">
        © {new Date().getFullYear()} TransitIQ – Smart Mobility & Journey Assistant.
      </div>
    </footer>
  );
}
