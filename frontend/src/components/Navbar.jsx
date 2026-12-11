import { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Bike,
  Compass,
  Fuel,
  Globe,
  Heart,
  History,
  LayoutDashboard,
  LogOut,
  Menu,
  User,
  Wallet,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const { t, i18n } = useTranslation();
  const { isAuthenticated, user, logout, changeLanguage } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const navItems = [
    { to: '/planner', label: t('nav.planner'), icon: Compass },
    { to: '/bike-planner', label: t('nav.bike'), icon: Bike },
    { to: '/petrol-prices', label: t('nav.petrol'), icon: Fuel },
    ...(isAuthenticated
      ? [
          { to: '/dashboard', label: t('nav.dashboard'), icon: LayoutDashboard },
          { to: '/budget', label: t('nav.budget'), icon: Wallet },
          { to: '/history', label: t('nav.history'), icon: History },
          { to: '/favourites', label: t('nav.favourites'), icon: Heart },
        ]
      : []),
  ];

  const handleLogout = () => {
    logout();
    setMobileOpen(false);
    navigate('/');
  };

  return (
    <header className="sticky top-0 z-40 border-b border-emerald-950/10 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#123B32] text-[#A3D977] shadow-sm">
            <Compass className="h-5 w-5" />
          </div>
          <div>
            <span className="block text-lg font-extrabold tracking-tight text-[#123B32]">
              TransitIQ
            </span>
            <span className="hidden text-[11px] font-medium text-[#738078] sm:block">
              {t('app.region')}
            </span>
          </div>
        </Link>

        {/* Desktop Nav */}
        <nav className="hidden items-center gap-1 lg:flex">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `inline-flex items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-medium transition ${
                  isActive
                    ? 'bg-[#123B32] text-white'
                    : 'text-[#17221E] hover:bg-emerald-50 hover:text-[#123B32]'
                }`
              }
            >
              <Icon className="h-4 w-4" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        {/* Right Controls */}
        <div className="hidden items-center gap-2.5 lg:flex">
          <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-[#F6F8F6] px-2 py-1">
            <Globe className="h-4 w-4 text-[#24765A]" />
            <select
              aria-label="Language selector"
              value={i18n.language}
              onChange={(e) => changeLanguage(e.target.value)}
              className="bg-transparent text-xs font-semibold text-[#17221E] focus:outline-none"
            >
              <option value="en">EN</option>
              <option value="te">తెలుగు</option>
              <option value="hi">हिन्दी</option>
            </select>
          </div>

          {isAuthenticated ? (
            <>
              <Link
                to="/profile"
                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3 py-2 text-sm font-medium text-[#17221E] hover:bg-emerald-50"
              >
                <User className="h-4 w-4 text-[#24765A]" />
                <span className="max-w-[110px] truncate">{user?.full_name}</span>
              </Link>
              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-1.5 rounded-xl bg-slate-100 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-rose-50 hover:text-rose-700"
              >
                <LogOut className="h-4 w-4" />
                <span>{t('nav.logout')}</span>
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn-secondary py-2">
                {t('nav.login')}
              </Link>
              <Link to="/register" className="btn-primary py-2">
                {t('nav.register')}
              </Link>
            </>
          )}
        </div>

        {/* Mobile menu toggle */}
        <button
          onClick={() => setMobileOpen((prev) => !prev)}
          className="inline-flex items-center justify-center rounded-xl border border-slate-200 p-2 text-[#123B32] lg:hidden"
          aria-label="Toggle menu"
        >
          {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="border-t border-slate-200 bg-white px-4 py-4 lg:hidden">
          <div className="flex flex-col gap-1.5">
            {navItems.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                onClick={() => setMobileOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-2 rounded-xl px-3 py-2.5 text-sm font-medium ${
                    isActive ? 'bg-[#123B32] text-white' : 'text-[#17221E] hover:bg-emerald-50'
                  }`
                }
              >
                <Icon className="h-4 w-4" />
                <span>{label}</span>
              </NavLink>
            ))}

            <div className="my-2 flex items-center justify-between rounded-xl border border-slate-200 px-3 py-2">
              <span className="flex items-center gap-2 text-sm font-medium text-[#738078]">
                <Globe className="h-4 w-4 text-[#24765A]" /> Language
              </span>
              <select
                value={i18n.language}
                onChange={(e) => changeLanguage(e.target.value)}
                className="bg-transparent text-sm font-semibold text-[#17221E] focus:outline-none"
              >
                <option value="en">English</option>
                <option value="te">తెలుగు (Telugu)</option>
                <option value="hi">हिन्दी (Hindi)</option>
              </select>
            </div>

            {isAuthenticated ? (
              <div className="flex gap-2 pt-1">
                <Link
                  to="/profile"
                  onClick={() => setMobileOpen(false)}
                  className="btn-secondary flex-1"
                >
                  {t('nav.profile')}
                </Link>
                <button onClick={handleLogout} className="btn-primary flex-1 bg-rose-700 hover:bg-rose-800">
                  {t('nav.logout')}
                </button>
              </div>
            ) : (
              <div className="flex gap-2 pt-1">
                <Link to="/login" onClick={() => setMobileOpen(false)} className="btn-secondary flex-1">
                  {t('nav.login')}
                </Link>
                <Link to="/register" onClick={() => setMobileOpen(false)} className="btn-primary flex-1">
                  {t('nav.register')}
                </Link>
              </div>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
