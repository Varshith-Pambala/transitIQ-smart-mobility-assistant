import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  Tooltip,
} from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';
import { AlertTriangle, PlusCircle, Trash2, Wallet } from 'lucide-react';
import { budgetAPI, expenseAPI } from '../services/api';

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

export default function BudgetPage() {
  const { t } = useTranslation();

  const [summary, setSummary] = useState(null);
  const [expenses, setExpenses] = useState([]);
  const [budgetForm, setBudgetForm] = useState({
    daily_limit_inr: 200,
    monthly_limit_inr: 4500,
    warning_threshold_pct: 80,
  });
  const [expenseForm, setExpenseForm] = useState({
    transport_type: 'metro',
    amount_inr: '',
    source: '',
    destination: '',
    notes: '',
  });
  const [loading, setLoading] = useState(true);
  const [toast, setToast] = useState('');
  const [error, setError] = useState('');

  const loadData = async () => {
    try {
      const [sumData, expData] = await Promise.all([budgetAPI.summary(), expenseAPI.list()]);
      setSummary(sumData);
      setExpenses(expData);
      setBudgetForm({
        daily_limit_inr: sumData.daily_limit_inr,
        monthly_limit_inr: sumData.monthly_limit_inr,
        warning_threshold_pct: sumData.warning_threshold_pct,
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleBudgetSave = async (e) => {
    e.preventDefault();
    setError('');
    setToast('');
    try {
      await budgetAPI.upsert({
        daily_limit_inr: Number(budgetForm.daily_limit_inr),
        monthly_limit_inr: Number(budgetForm.monthly_limit_inr),
        warning_threshold_pct: Number(budgetForm.warning_threshold_pct),
      });
      setToast('Updated daily and monthly travel budget limits.');
      await loadData();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleAddExpense = async (e) => {
    e.preventDefault();
    setError('');
    setToast('');
    try {
      await expenseAPI.create({
        transport_type: expenseForm.transport_type,
        amount_inr: Number(expenseForm.amount_inr),
        source: expenseForm.source || null,
        destination: expenseForm.destination || null,
        notes: expenseForm.notes || null,
      });
      setExpenseForm({ transport_type: 'metro', amount_inr: '', source: '', destination: '', notes: '' });
      setToast('Expense recorded.');
      await loadData();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDeleteExpense = async (id) => {
    try {
      await expenseAPI.remove(id);
      await loadData();
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="h-9 w-9 animate-spin rounded-full border-4 border-[#123B32] border-t-transparent" />
      </div>
    );
  }

  const breakdown = summary?.breakdown_by_mode || { metro: 0, bus: 0, bike: 0 };
  const doughnutData = {
    labels: [t('transport.metro'), t('transport.bus'), t('transport.bike')],
    datasets: [
      {
        data: [breakdown.metro, breakdown.bus, breakdown.bike],
        backgroundColor: ['#D32F2F', '#24765A', '#123B32'],
        borderWidth: 0,
      },
    ],
  };

  const trend = summary?.daily_trend || [];
  const barData = {
    labels: trend.map((d) => d.date.slice(5)),
    datasets: [
      {
        label: 'Daily Spend (₹)',
        data: trend.map((d) => d.amount_inr),
        backgroundColor: '#24765A',
        borderRadius: 6,
      },
    ],
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <div>
        <h1 className="flex items-center gap-2.5 text-2xl font-extrabold text-[#123B32]">
          <Wallet className="h-7 w-7 text-[#24765A]" />
          <span>{t('budget.title')}</span>
        </h1>
      </div>

      {/* Warning / Exceeded Alerts */}
      {(summary?.daily_exceeded || summary?.monthly_exceeded) && (
        <div className="flex items-center gap-2.5 rounded-2xl border border-rose-300 bg-rose-50 p-4 text-sm font-semibold text-rose-800">
          <AlertTriangle className="h-5 w-5 shrink-0" />
          <span>{t('budget.exceededBanner')}</span>
        </div>
      )}
      {!(summary?.daily_exceeded || summary?.monthly_exceeded) &&
        (summary?.daily_warning || summary?.monthly_warning) && (
          <div className="flex items-center gap-2.5 rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm font-semibold text-amber-900">
            <AlertTriangle className="h-5 w-5 shrink-0" />
            <span>{t('budget.warningBanner')}</span>
          </div>
        )}

      {error && <div className="rounded-xl bg-rose-50 p-3 text-sm text-rose-700">{error}</div>}
      {toast && <div className="rounded-xl bg-emerald-50 p-3 text-sm font-medium text-[#123B32]">{toast}</div>}

      {/* Summary KPIs */}
      <div className="grid gap-4 sm:grid-cols-4">
        <div className="card-surface p-5">
          <p className="text-xs font-semibold text-[#738078]">Today's Spend</p>
          <p className="mt-1 text-2xl font-extrabold text-[#123B32]">₹{summary?.today_spent_inr.toFixed(2)}</p>
          <p className="text-xs text-[#738078]">{summary?.daily_utilization_pct}% of ₹{summary?.daily_limit_inr}</p>
        </div>
        <div className="card-surface p-5">
          <p className="text-xs font-semibold text-[#738078]">Daily Remaining</p>
          <p className="mt-1 text-2xl font-extrabold text-[#24765A]">₹{summary?.daily_remaining_inr.toFixed(2)}</p>
        </div>
        <div className="card-surface p-5">
          <p className="text-xs font-semibold text-[#738078]">Monthly Spend</p>
          <p className="mt-1 text-2xl font-extrabold text-[#123B32]">₹{summary?.month_spent_inr.toFixed(2)}</p>
          <p className="text-xs text-[#738078]">{summary?.monthly_utilization_pct}% of ₹{summary?.monthly_limit_inr}</p>
        </div>
        <div className="card-surface p-5">
          <p className="text-xs font-semibold text-[#738078]">Monthly Remaining</p>
          <p className="mt-1 text-2xl font-extrabold text-[#24765A]">₹{summary?.monthly_remaining_inr.toFixed(2)}</p>
        </div>
      </div>

      {/* Forms */}
      <div className="grid gap-6 lg:grid-cols-2">
        <form onSubmit={handleBudgetSave} className="card-surface space-y-4 p-6">
          <h2 className="text-lg font-bold text-[#123B32]">{t('budget.updateLimits')}</h2>
          <div className="grid gap-4 sm:grid-cols-3">
            <div>
              <label className="mb-1 block text-xs font-semibold">{t('budget.dailyLimit')}</label>
              <input
                type="number"
                min="0"
                step="10"
                required
                value={budgetForm.daily_limit_inr}
                onChange={(e) => setBudgetForm({ ...budgetForm, daily_limit_inr: e.target.value })}
                className="input-field"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">{t('budget.monthlyLimit')}</label>
              <input
                type="number"
                min="0"
                step="50"
                required
                value={budgetForm.monthly_limit_inr}
                onChange={(e) => setBudgetForm({ ...budgetForm, monthly_limit_inr: e.target.value })}
                className="input-field"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">{t('budget.warningThreshold')}</label>
              <input
                type="number"
                min="10"
                max="100"
                required
                value={budgetForm.warning_threshold_pct}
                onChange={(e) => setBudgetForm({ ...budgetForm, warning_threshold_pct: e.target.value })}
                className="input-field"
              />
            </div>
          </div>
          <button type="submit" className="btn-primary">{t('budget.updateLimits')}</button>
        </form>

        <form onSubmit={handleAddExpense} className="card-surface space-y-4 p-6">
          <h2 className="text-lg font-bold text-[#123B32]">{t('budget.addExpense')}</h2>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-semibold">{t('budget.mode')}</label>
              <select
                value={expenseForm.transport_type}
                onChange={(e) => setExpenseForm({ ...expenseForm, transport_type: e.target.value })}
                className="input-field"
              >
                <option value="metro">{t('transport.metro')}</option>
                <option value="bus">{t('transport.bus')}</option>
                <option value="bike">{t('transport.bike')} (Petrol)</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">{t('budget.amount')}</label>
              <input
                type="number"
                min="1"
                step="0.5"
                required
                value={expenseForm.amount_inr}
                onChange={(e) => setExpenseForm({ ...expenseForm, amount_inr: e.target.value })}
                placeholder="e.g., 45"
                className="input-field"
              />
            </div>
            <input
              type="text"
              value={expenseForm.source}
              onChange={(e) => setExpenseForm({ ...expenseForm, source: e.target.value })}
              placeholder="From (optional)"
              className="input-field"
            />
            <input
              type="text"
              value={expenseForm.destination}
              onChange={(e) => setExpenseForm({ ...expenseForm, destination: e.target.value })}
              placeholder="To (optional)"
              className="input-field"
            />
          </div>
          <input
            type="text"
            value={expenseForm.notes}
            onChange={(e) => setExpenseForm({ ...expenseForm, notes: e.target.value })}
            placeholder="Notes (e.g., Ameerpet metro card recharge)"
            className="input-field"
          />
          <button type="submit" className="btn-primary">
            <PlusCircle className="h-4 w-4" />
            <span>{t('budget.addExpense')}</span>
          </button>
        </form>
      </div>

      {/* Charts */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="card-surface p-6 lg:col-span-5">
          <h2 className="text-base font-bold text-[#123B32]">Expenses by Transport Mode</h2>
          <div className="mx-auto mt-4 h-64 max-w-xs">
            <Doughnut
              data={doughnutData}
              options={{ maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }}
            />
          </div>
        </div>
        <div className="card-surface p-6 lg:col-span-7">
          <h2 className="text-base font-bold text-[#123B32]">14-Day Spending Trend</h2>
          <div className="mt-4 h-64">
            <Bar
              data={barData}
              options={{
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: { y: { beginAtZero: true } },
              }}
            />
          </div>
        </div>
      </div>

      {/* Expense List */}
      <div className="card-surface p-6">
        <h2 className="text-lg font-bold text-[#123B32]">Recent Travel Expenses</h2>
        {expenses.length === 0 ? (
          <p className="mt-4 text-sm text-[#738078]">{t('common.noData')}</p>
        ) : (
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 text-xs uppercase text-[#738078]">
                <tr>
                  <th className="py-2.5 pr-4">{t('budget.date')}</th>
                  <th className="py-2.5 pr-4">{t('budget.mode')}</th>
                  <th className="py-2.5 pr-4">Route / Notes</th>
                  <th className="py-2.5 pr-4">{t('budget.amount')}</th>
                  <th className="py-2.5">{t('common.actions')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {expenses.map((exp) => (
                  <tr key={exp.id}>
                    <td className="py-3 pr-4 text-xs text-[#738078]">{exp.expense_date}</td>
                    <td className="py-3 pr-4 font-semibold capitalize text-[#123B32]">{exp.transport_type}</td>
                    <td className="py-3 pr-4 text-xs text-[#17221E]">
                      {exp.source && exp.destination ? `${exp.source} → ${exp.destination}` : ''}
                      {exp.notes ? ` (${exp.notes})` : ''}
                    </td>
                    <td className="py-3 pr-4 font-bold text-[#24765A]">₹{exp.amount_inr.toFixed(2)}</td>
                    <td className="py-3">
                      <button
                        onClick={() => handleDeleteExpense(exp.id)}
                        className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                        title={t('common.delete')}
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
