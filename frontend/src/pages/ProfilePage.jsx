import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Save, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { authAPI, bikeAPI, preferencesAPI } from '../services/api';

export default function ProfilePage() {
  const { t } = useTranslation();
  const { user, refreshUser, changeLanguage } = useAuth();

  const [bikes, setBikes] = useState([]);
  const [profileForm, setProfileForm] = useState({
    full_name: user?.full_name || '',
    phone: user?.phone || '',
    home_city: user?.home_city || 'Hyderabad',
  });
  const [prefForm, setPrefForm] = useState({
    preferred_language: user?.preferences?.preferred_language || 'en',
    preferred_bike_model: user?.preferences?.preferred_bike_model || 'Hero Splendor Plus',
    default_mileage_kmpl: user?.preferences?.default_mileage_kmpl || 40,
    preferred_petrol_city: user?.preferences?.preferred_petrol_city || 'Hyderabad',
    preferred_petrol_price: user?.preferences?.preferred_petrol_price || 107.41,
  });
  const [toast, setToast] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    bikeAPI.models().then(setBikes).catch(() => {});
    preferencesAPI.get().then((p) => {
      setPrefForm({
        preferred_language: p.preferred_language,
        preferred_bike_model: p.preferred_bike_model || 'Hero Splendor Plus',
        default_mileage_kmpl: p.default_mileage_kmpl,
        preferred_petrol_city: p.preferred_petrol_city,
        preferred_petrol_price: p.preferred_petrol_price,
      });
    }).catch(() => {});
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setError('');
    setToast('');
    try {
      await authAPI.updateMe(profileForm);
      await preferencesAPI.update({
        ...prefForm,
        default_mileage_kmpl: Number(prefForm.default_mileage_kmpl),
        preferred_petrol_price: Number(prefForm.preferred_petrol_price),
      });
      await changeLanguage(prefForm.preferred_language);
      await refreshUser();
      setToast('Profile and mobility preferences updated.');
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6 px-4 py-8 sm:px-6">
      <div>
        <h1 className="flex items-center gap-2.5 text-2xl font-extrabold text-[#123B32]">
          <User className="h-7 w-7 text-[#24765A]" />
          <span>{t('nav.profile')} & Settings</span>
        </h1>
        <p className="mt-1 text-sm text-[#738078]">
          Account: {user?.email} · Member since {user?.created_at?.slice(0, 10)}
        </p>
      </div>

      {error && <div className="rounded-xl bg-rose-50 p-3 text-sm text-rose-700">{error}</div>}
      {toast && <div className="rounded-xl bg-emerald-50 p-3 text-sm font-medium text-[#123B32]">{toast}</div>}

      <form onSubmit={handleSave} className="card-surface space-y-5 p-6">
        <h2 className="text-lg font-bold text-[#123B32]">Account Details</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-semibold">Full Name</label>
            <input
              type="text"
              required
              value={profileForm.full_name}
              onChange={(e) => setProfileForm({ ...profileForm, full_name: e.target.value })}
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Home City</label>
            <input
              type="text"
              required
              value={profileForm.home_city}
              onChange={(e) => setProfileForm({ ...profileForm, home_city: e.target.value })}
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Phone</label>
            <input
              type="text"
              value={profileForm.phone}
              onChange={(e) => setProfileForm({ ...profileForm, phone: e.target.value })}
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Preferred Language</label>
            <select
              value={prefForm.preferred_language}
              onChange={(e) => setPrefForm({ ...prefForm, preferred_language: e.target.value })}
              className="input-field"
            >
              <option value="en">English</option>
              <option value="te">తెలుగు (Telugu)</option>
              <option value="hi">हिन्दी (Hindi)</option>
            </select>
          </div>
        </div>

        <hr className="border-slate-200" />
        <h2 className="text-lg font-bold text-[#123B32]">Default Bike & Petrol Preferences</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-semibold">Preferred Bike Model</label>
            <select
              value={prefForm.preferred_bike_model}
              onChange={(e) => setPrefForm({ ...prefForm, preferred_bike_model: e.target.value })}
              className="input-field"
            >
              {bikes.map((b) => (
                <option key={b.id} value={b.model_name}>
                  {b.model_name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Default Mileage (km/L)</label>
            <input
              type="number"
              min="5"
              max="150"
              step="0.5"
              value={prefForm.default_mileage_kmpl}
              onChange={(e) => setPrefForm({ ...prefForm, default_mileage_kmpl: e.target.value })}
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Preferred Petrol City</label>
            <input
              type="text"
              value={prefForm.preferred_petrol_city}
              onChange={(e) => setPrefForm({ ...prefForm, preferred_petrol_city: e.target.value })}
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Default Petrol Price (₹/L)</label>
            <input
              type="number"
              min="10"
              max="300"
              step="0.01"
              value={prefForm.preferred_petrol_price}
              onChange={(e) => setPrefForm({ ...prefForm, preferred_petrol_price: e.target.value })}
              className="input-field"
            />
          </div>
        </div>

        <button type="submit" className="btn-primary">
          <Save className="h-4 w-4" />
          <span>{t('common.save')}</span>
        </button>
      </form>
    </div>
  );
}
