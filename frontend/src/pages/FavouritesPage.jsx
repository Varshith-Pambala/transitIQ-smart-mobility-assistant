import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Heart, PlusCircle, Trash2 } from 'lucide-react';
import LocationPickerInput from '../components/LocationPickerInput';
import { favouritesAPI, locationAPI } from '../services/api';

export default function FavouritesPage() {
  const { t } = useTranslation();
  const [favourites, setFavourites] = useState([]);
  const [locations, setLocations] = useState([]);
  const [form, setForm] = useState({
    label: '',
    source: 'Kukatpally',
    destination: 'HITEC City',
    preferred_transport: 'metro',
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    try {
      const [favs, locs] = await Promise.all([favouritesAPI.list(), locationAPI.list()]);
      setFavourites(favs);
      setLocations(locs);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const created = await favouritesAPI.create(form);
      setFavourites((prev) => [created, ...prev]);
      setForm((prev) => ({ ...prev, label: '' }));
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (id) => {
    await favouritesAPI.remove(id);
    setFavourites((prev) => prev.filter((f) => f.id !== id));
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div>
        <h1 className="flex items-center gap-2.5 text-2xl font-extrabold text-[#123B32]">
          <Heart className="h-7 w-7 text-rose-600" />
          <span>{t('nav.favourites')}</span>
        </h1>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <form onSubmit={handleAdd} className="card-surface space-y-4 p-6 lg:col-span-4">
          <h2 className="text-lg font-bold text-[#123B32]">Save New Favourite Route</h2>
          <div>
            <label className="mb-1 block text-xs font-semibold">Route Label</label>
            <input
              type="text"
              value={form.label}
              onChange={(e) => setForm({ ...form, label: e.target.value })}
              placeholder="e.g., Daily Office Commute"
              className="input-field"
            />
          </div>
          <LocationPickerInput
            label={t('common.source')}
            value={{ name: form.source }}
            onSelectPlace={(p) => setForm({ ...form, source: p.name })}
            onClear={() => setForm({ ...form, source: '' })}
            allowCurrentLocation={true}
            localLocations={locations}
            required
          />
          <LocationPickerInput
            label={t('common.destination')}
            value={{ name: form.destination }}
            onSelectPlace={(p) => setForm({ ...form, destination: p.name })}
            onClear={() => setForm({ ...form, destination: '' })}
            localLocations={locations}
            required
          />
          <div>
            <label className="mb-1 block text-xs font-semibold">Preferred Transport</label>
            <select
              value={form.preferred_transport}
              onChange={(e) => setForm({ ...form, preferred_transport: e.target.value })}
              className="input-field"
            >
              <option value="metro">{t('transport.metro')}</option>
              <option value="bus">{t('transport.bus')}</option>
              <option value="bike">{t('transport.bike')}</option>
              <option value="combined">{t('transport.combined')}</option>
            </select>
          </div>
          {error && <p className="text-xs text-rose-600">{error}</p>}
          <button type="submit" className="btn-primary w-full">
            <PlusCircle className="h-4 w-4" />
            <span>{t('common.save')}</span>
          </button>
        </form>

        <div className="card-surface p-6 lg:col-span-8">
          <h2 className="text-lg font-bold text-[#123B32]">Your Saved Routes</h2>
          {loading ? (
            <p className="mt-4 text-sm text-[#738078]">{t('common.loading')}</p>
          ) : favourites.length === 0 ? (
            <p className="mt-4 text-sm text-[#738078]">{t('common.noData')}</p>
          ) : (
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              {favourites.map((fav) => (
                <div key={fav.id} className="rounded-2xl border border-slate-200 p-4">
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="font-bold text-[#123B32]">{fav.label}</p>
                      <p className="mt-1 text-sm text-[#17221E]">
                        {fav.source} → {fav.destination}
                      </p>
                      <span className="mt-2 inline-block rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold uppercase text-[#24765A]">
                        {fav.preferred_transport}
                      </span>
                    </div>
                    <button
                      onClick={() => handleDelete(fav.id)}
                      className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                      title={t('common.delete')}
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                  <Link
                    to={`/planner?from=${encodeURIComponent(fav.source)}&to=${encodeURIComponent(fav.destination)}`}
                    className="btn-secondary mt-4 w-full py-2 text-xs"
                  >
                    Compare Options Now
                  </Link>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
