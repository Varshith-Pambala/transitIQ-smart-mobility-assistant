import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { authAPI, preferencesAPI } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const { i18n } = useTranslation();
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const applyLanguage = useCallback(
    (lang) => {
      if (lang && ['en', 'te', 'hi'].includes(lang)) {
        i18n.changeLanguage(lang);
        localStorage.setItem('transitiq_lang', lang);
      }
    },
    [i18n]
  );

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem('transitiq_token');
    if (!token) {
      setUser(null);
      setLoading(false);
      return null;
    }
    try {
      const me = await authAPI.me();
      setUser(me);
      if (me?.preferences?.preferred_language) {
        applyLanguage(me.preferences.preferred_language);
      }
      return me;
    } catch (err) {
      if (err?.status === 401 || err?.status === 403) {
        localStorage.removeItem('transitiq_token');
        setUser(null);
      }
      return null;
    } finally {
      setLoading(false);
    }
  }, [applyLanguage]);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const login = async (credentials) => {
    const data = await authAPI.login(credentials);
    localStorage.setItem('transitiq_token', data.access_token);
    setUser(data.user);
    if (data.user?.preferences?.preferred_language) {
      applyLanguage(data.user.preferences.preferred_language);
    }
    return data.user;
  };

  const register = async (payload) => {
    const data = await authAPI.register(payload);
    localStorage.setItem('transitiq_token', data.access_token);
    setUser(data.user);
    return data.user;
  };

  const logout = () => {
    localStorage.removeItem('transitiq_token');
    setUser(null);
  };

  const changeLanguage = async (lang) => {
    applyLanguage(lang);
    if (localStorage.getItem('transitiq_token')) {
      try {
        await preferencesAPI.updateLanguage(lang);
        setUser((prev) =>
          prev
            ? {
                ...prev,
                preferences: { ...(prev.preferences || {}), preferred_language: lang },
              }
            : prev
        );
      } catch {
        // Keep local language active even if network fails briefly
      }
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
        refreshUser,
        changeLanguage,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used inside AuthProvider');
  }
  return ctx;
}
