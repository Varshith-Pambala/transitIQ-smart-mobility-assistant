import { lazy, Suspense } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import MainLayout from './layouts/MainLayout';
import ProtectedRoute from './components/ProtectedRoute';

const LandingPage = lazy(() => import('./pages/LandingPage'));
const LoginPage = lazy(() => import('./pages/LoginPage'));
const RegisterPage = lazy(() => import('./pages/RegisterPage'));
const DashboardPage = lazy(() => import('./pages/DashboardPage'));
const JourneyPlannerPage = lazy(() => import('./pages/JourneyPlannerPage'));
const MetroPlannerPage = lazy(() => import('./pages/MetroPlannerPage'));
const BusPlannerPage = lazy(() => import('./pages/BusPlannerPage'));
const BikePlannerPage = lazy(() => import('./pages/BikePlannerPage'));
const PetrolPricesPage = lazy(() => import('./pages/PetrolPricesPage'));
const BudgetPage = lazy(() => import('./pages/BudgetPage'));
const HistoryPage = lazy(() => import('./pages/HistoryPage'));
const FavouritesPage = lazy(() => import('./pages/FavouritesPage'));
const ProfilePage = lazy(() => import('./pages/ProfilePage'));

function PageLoader() {
  return (
    <div className="flex min-h-[60vh] items-center justify-center">
      <div className="h-9 w-9 animate-spin rounded-full border-4 border-[#123B32] border-t-transparent" />
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Suspense fallback={<PageLoader />}>
          <Routes>
            <Route element={<MainLayout />}>
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/planner" element={<JourneyPlannerPage />} />
              <Route path="/metro" element={<MetroPlannerPage />} />
              <Route path="/bus" element={<BusPlannerPage />} />
              <Route path="/bike-planner" element={<BikePlannerPage />} />
              <Route path="/petrol-prices" element={<PetrolPricesPage />} />

              <Route
                path="/dashboard"
                element={
                  <ProtectedRoute>
                    <DashboardPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/budget"
                element={
                  <ProtectedRoute>
                    <BudgetPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/history"
                element={
                  <ProtectedRoute>
                    <HistoryPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/favourites"
                element={
                  <ProtectedRoute>
                    <FavouritesPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/profile"
                element={
                  <ProtectedRoute>
                    <ProfilePage />
                  </ProtectedRoute>
                }
              />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Route>
          </Routes>
        </Suspense>
      </AuthProvider>
    </BrowserRouter>
  );
}
