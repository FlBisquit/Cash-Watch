import { useCallback, useEffect, useMemo, useState } from "react";
import { getProfile, login, register } from "../api.js";
import { AuthContext } from "./AuthContext.js";

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("token"));
  const [profile, setProfile] = useState(null);
  const [isLogin, setIsLogin] = useState(true);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!token) return undefined;
    let cancelled = false;
    getProfile(token)
      .then((data) => {
        if (!cancelled) setProfile(data);
      })
      .catch((err) => {
        if (cancelled) return;
        if (err.status === 401 || err.status === 404) {
          localStorage.removeItem("token");
          setToken(null);
          setProfile(null);
          setError("");
        } else {
          setError(err.message);
        }
      });
    return () => {
      cancelled = true;
    };
  }, [token]);

  const handleAuthSubmit = useCallback(
    async (e) => {
      e.preventDefault();
      const body = Object.fromEntries(new FormData(e.currentTarget));
      setError("");
      setLoading(true);
      try {
        const newToken = await (isLogin ? login : register)(body);
        localStorage.setItem("token", newToken);
        setProfile(null);
        setToken(newToken);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    },
    [isLogin],
  );

  const refreshProfile = useCallback(async () => {
    if (!token) return null;
    const data = await getProfile(token);
    setProfile(data);
    return data;
  }, [token]);

  const logout = useCallback(() => {
    localStorage.removeItem("token");
    setToken(null);
    setProfile(null);
    setError("");
  }, []);

  const toggleMode = useCallback(() => {
    setIsLogin((value) => !value);
    setError("");
  }, []);

  const value = useMemo(
    () => ({
      token,
      profile: token ? profile : null,
      isLogin,
      error,
      loading,
      setError,
      handleAuthSubmit,
      refreshProfile,
      logout,
      toggleMode,
    }),
    [
      token,
      profile,
      isLogin,
      error,
      loading,
      handleAuthSubmit,
      refreshProfile,
      logout,
      toggleMode,
    ],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
