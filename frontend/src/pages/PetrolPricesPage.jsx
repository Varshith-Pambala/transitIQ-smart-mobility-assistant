import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { AlertCircle, Fuel, Info, PlusCircle } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { petrolAPI } from '../services/api';

export default function PetrolPricesPage() {
  const { t } = useTranslation();
  const { isAuthenticated } = useAuth();

  const [prices, setPrices] = useState([]);
  const [stateFilter, setStateFilter] = useState('');
  const [form, setForm] = useState({
    location_name: 'Hyderabad',
    state: 'Telangana',
    price_per_litre: '',
    source_note: 'Manually entered local petrol station rate',
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  const loadPrices = async (stateVal = '') => {
    setLoading(true);
    try {
      const data = await petrolAPI.prices(stateVal ? { state: stateVal } : {});
      setPrices(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPrices();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setToast('');
    if (!isAuthenticated) {
      setError(t('common.loginRequired'));
      return;
    }
    try {
      await petrolAPI.addPrice({
        ...form,
        price_per_litre: Number(form.price_per_litre),
      });
      setToast(`Saved ₹${Number(form.price_per_litre).toFixed(2)}/L for ${form.location_name}.`);
      setForm((prev) => ({ ...prev, price_per_litre: '' }));
      loadPrices(stateFilter);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div>
        <h1 className="flex items-center gap-2.5 text-2xl font-extrabold text-[#123B32]">
          <Fuel className="h-7 w-7 text-[#24765A]" />
          <span>{t('nav.petrol')} — Telangana & Andhra Pradesh</span>
        </h1>
        <p className="mt-1 text-sm text-[#738078]">
          View reference petrol prices and store your manual pump rates for bike calculations.
        </p>
      </div>

      <div className="flex items-start gap-2.5 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-900">
        <Info className="mt-0.5 h-4 w-4 shrink-0" />
        <span>
          Transparency Notice: TransitIQ does not fabricate a live fuel-station feed. Seed prices are illustrative reference estimates, and any rate you add is clearly labeled as manually entered / user-provided.
        </span>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <form onSubmit={handleSubmit} className="card-surface space-y-4 p-6 lg:col-span-4">
          <h2 className="text-lg font-bold text-[#123B32]">Add Manual Petrol Price</h2>
          <div>
            <label className="mb-1 block text-xs font-semibold">State</label>
            <select
              value={form.state}
              onChange={(e) => setForm({ ...form, state: e.target.value })}
              className="input-field"
            >
              <option value="Telangana">Telangana</option>
              <option value="Andhra Pradesh">Andhra Pradesh</option>
            </select>
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">City / Location</label>
            <input
              type="text"
              required
              value={form.location_name}
              onChange={(e) => setForm({ ...form, location_name: e.target.value })}
              placeholder="e.g., Hyderabad, Warangal, Vijayawada"
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Petrol Price (₹/litre)</label>
            <input
              type="number"
              required
              min="10"
              max="300"
              step="0.01"
              value={form.price_per_litre}
              onChange={(e) => setForm({ ...form, price_per_litre: e.target.value })}
              placeholder="e.g., 107.41"
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Source Note</label>
            <input
              type="text"
              value={form.source_note}
              onChange={(e) => setForm({ ...form, source_note: e.target.value })}
              className="input-field"
            />
          </div>

          {error && (
            <div className="flex items-center gap-2 rounded-xl bg-rose-50 p-3 text-xs text-rose-700">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}
          {toast && (
            <div className="rounded-xl bg-emerald-50 p-3 text-xs font-medium text-[#123B32]">{toast}</div>
          )}

          <button type="submit" className="btn-primary w-full">
            <PlusCircle className="h-4 w-4" />
            <span>Save Manual Price</span>
          </button>
        </form>

        <div className="card-surface p-6 lg:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-lg font-bold text-[#123B32]">Stored Petrol Rates</h2>
            <select
              value={stateFilter}
              onChange={(e) => {
                setStateFilter(e.target.value);
                loadPrices(e.target.value);
              }}
              className="rounded-xl border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold"
            >
              <option value="">All States (TG & AP)</option>
              <option value="Telangana">Telangana</option>
              <option value="Andhra Pradesh">Andhra Pradesh</option>
            </select>
          </div>

          {loading ? (
            <p className="mt-6 text-sm text-[#738078]">{t('common.loading')}</p>
          ) : (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 text-xs uppercase text-[#738078]">
                  <tr>
                    <th className="py-2.5 pr-4">Location</th>
                    <th className="py-2.5 pr-4">State</th>
                    <th className="py-2.5 pr-4">Price / L</th>
                    <th className="py-2.5 pr-4">Date</th>
                    <th className="py-2.5">Source</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {prices.map((p) => (
                    <tr key={p.id}>
                      <td className="py-3 pr-4 font-semibold text-[#123B32]">{p.location_name}</td>
                      <td className="py-3 pr-4 text-[#738078]">{p.state}</td>
                      <td className="py-3 pr-4 font-bold text-[#24765A]">₹{p.price_per_litre.toFixed(2)}</td>
                      <td className="py-3 pr-4 text-xs text-[#738078]">{p.price_date}</td>
                      <td className="py-3">
                        <span
                          className={`inline-block rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                            p.source_type === 'manual'
                              ? 'bg-emerald-100 text-[#123B32]'
                              : 'bg-slate-100 text-slate-700'
                          }`}
                        >
                          {p.source_type === 'manual' ? t('common.manualBadge') : 'Reference Estimate'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
