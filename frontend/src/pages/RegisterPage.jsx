import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { UserPlus, AlertCircle } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function RegisterPage() {
  const { t } = useTranslation();
  const { register } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    phone: '',
    home_city: 'Hyderabad',
  });
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await register(form);
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto flex min-h-[75vh] max-w-md items-center px-4 py-12">
      <div className="card-surface w-full p-7">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#123B32] text-[#A3D977]">
            <UserPlus className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-[#123B32]">{t('nav.register')}</h1>
            <p className="text-xs text-[#738078]">Create your TransitIQ commuter account</p>
          </div>
        </div>

        {error && (
          <div className="mt-4 flex items-start gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-3.5">
          <div>
            <label className="mb-1 block text-xs font-semibold">Full Name</label>
            <input
              type="text"
              required
              minLength={2}
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              placeholder="e.g., Sai Kiran Reddy"
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Email</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              placeholder="commuter@example.com"
              className="input-field"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold">Password (min 6 characters)</label>
            <input
              type="password"
              required
              minLength={6}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              placeholder="Create a secure password"
              className="input-field"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold">Home City</label>
              <select
                value={form.home_city}
                onChange={(e) => setForm({ ...form, home_city: e.target.value })}
                className="input-field"
              >
                <option value="Hyderabad">Hyderabad</option>
                <option value="Warangal">Warangal</option>
                <option value="Karimnagar">Karimnagar</option>
                <option value="Vijayawada">Vijayawada</option>
                <option value="Visakhapatnam">Visakhapatnam</option>
                <option value="Tirupati">Tirupati</option>
                <option value="Guntur">Guntur</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">Phone (Optional)</label>
              <input
                type="text"
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                placeholder="+91..."
                className="input-field"
              />
            </div>
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full py-3">
            {submitting ? t('common.loading') : t('nav.register')}
          </button>
        </form>

        <p className="mt-5 text-center text-sm text-[#738078]">
          Already registered?{' '}
          <Link to="/login" className="font-semibold text-[#24765A] hover:underline">
            {t('nav.login')}
          </Link>
        </p>
      </div>
    </div>
  );
}
