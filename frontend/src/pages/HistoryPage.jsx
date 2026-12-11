import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { History, Trash2 } from 'lucide-react';
import { historyAPI } from '../services/api';

export default function HistoryPage() {
  const { t } = useTranslation();
  const [items, setItems] = useState([]);
  const [mode, setMode] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [loading, setLoading] = useState(true);

  const fetchHistory = async (filters = {}) => {
    setLoading(true);
    try {
      const params = {};
      if (filters.mode) params.transport_type = filters.mode;
      if (filters.startDate) params.start_date = filters.startDate;
      if (filters.endDate) params.end_date = filters.endDate;
      const data = await historyAPI.list(params);
      setItems(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const applyFilters = (e) => {
    e.preventDefault();
    fetchHistory({ mode, startDate, endDate });
  };

  const handleDelete = async (id) => {
    await historyAPI.remove(id);
    setItems((prev) => prev.filter((i) => i.id !== id));
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div>
        <h1 className="flex items-center gap-2.5 text-2xl font-extrabold text-[#123B32]">
          <History className="h-7 w-7 text-[#24765A]" />
          <span>{t('history.title')}</span>
        </h1>
      </div>

      <form onSubmit={applyFilters} className="card-surface flex flex-wrap items-end gap-4 p-5">
        <div>
          <label className="mb-1 block text-xs font-semibold">{t('history.filterMode')}</label>
          <select value={mode} onChange={(e) => setMode(e.target.value)} className="input-field">
            <option value="">{t('history.allModes')}</option>
            <option value="metro">{t('transport.metro')}</option>
            <option value="bus">{t('transport.bus')}</option>
            <option value="bike">{t('transport.bike')}</option>
            <option value="combined">{t('transport.combined')}</option>
          </select>
        </div>
        <div>
          <label className="mb-1 block text-xs font-semibold">From Date</label>
          <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className="input-field" />
        </div>
        <div>
          <label className="mb-1 block text-xs font-semibold">To Date</label>
          <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} className="input-field" />
        </div>
        <button type="submit" className="btn-primary">{t('common.search')}</button>
        <button
          type="button"
          onClick={() => {
            setMode('');
            setStartDate('');
            setEndDate('');
            fetchHistory({});
          }}
          className="btn-secondary"
        >
          {t('history.clearFilters')}
        </button>
      </form>

      <div className="card-surface p-6">
        {loading ? (
          <p className="text-sm text-[#738078]">{t('common.loading')}</p>
        ) : items.length === 0 ? (
          <p className="text-sm text-[#738078]">{t('common.noData')}</p>
        ) : (
          <div className="space-y-4">
            {items.map((item) => (
              <div
                key={item.id}
                className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 p-4"
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-bold uppercase text-[#123B32]">
                      {item.transport_type}
                    </span>
                    <span className="text-xs text-[#738078]">{item.journey_date}</span>
                  </div>
                  <p className="mt-1.5 text-base font-bold text-[#17221E]">
                    {item.source} → {item.destination}
                  </p>
                  <p className="mt-0.5 text-xs text-[#738078]">
                    {item.distance_km} km · ~{item.estimated_duration_min} min
                    {item.bike_model_name ? ` · ${item.bike_model_name} (${item.mileage_used_kmpl} km/L, ${item.fuel_required_litres} L)` : ''}
                  </p>
                </div>

                <div className="flex items-center gap-3">
                  <span className="text-lg font-extrabold text-[#24765A]">
                    ₹{item.estimated_cost_inr.toFixed(2)}
                  </span>
                  <Link
                    to={`/planner?from=${encodeURIComponent(item.source)}&to=${encodeURIComponent(item.destination)}`}
                    className="btn-secondary py-1.5 text-xs"
                  >
                    Re-plan
                  </Link>
                  <button
                    onClick={() => handleDelete(item.id)}
                    className="rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                    title={t('common.delete')}
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
