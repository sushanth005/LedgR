import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";

export function LoginPage() {
  const navigate = useNavigate();
  const { login, startDemo, error: authError } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim() || !password) return;
    setSubmitting(true);
    try {
      await login(email.trim(), password);
      navigate("/");
    } catch {
      // error is set by useAuth
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemo = async () => {
    setSubmitting(true);
    try {
      await startDemo();
      navigate("/");
    } catch {
      // error is set by useAuth
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-6">
      <div className="w-full max-w-sm space-y-8">
        {/* Branding */}
        <div className="text-center">
          <h1 className="text-4xl font-extrabold text-[#102a43] tracking-tight">
            Ledg<span className="text-emerald-500">R</span>
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Voice-first bookkeeping for Indian micro-businesses
          </p>
        </div>

        {/* Error display */}
        {authError && (
          <div className="rounded-lg bg-red-50 p-3 text-center text-sm text-red-600 ring-1 ring-red-200">
            {authError}
          </div>
        )}

        {/* Login form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label
              htmlFor="email"
              className="block text-sm font-medium text-[#243b53]"
            >
              Email
            </label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
              autoComplete="email"
              className="mt-1 w-full min-h-[48px] rounded-xl border border-slate-300 px-4 py-2.5 text-base text-[#102a43] placeholder:text-slate-400 focus:border-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            />
          </div>

          <div>
            <label
              htmlFor="password"
              className="block text-sm font-medium text-[#243b53]"
            >
              Password
            </label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              autoComplete="current-password"
              className="mt-1 w-full min-h-[48px] rounded-xl border border-slate-300 px-4 py-2.5 text-base text-[#102a43] placeholder:text-slate-400 focus:border-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full min-h-[48px] rounded-xl bg-[#102a43] px-4 py-3 text-base font-semibold text-white shadow-sm active:scale-[0.98] transition-transform disabled:opacity-50"
          >
            {submitting ? "Signing in…" : "Sign In"}
          </button>
        </form>

        {/* Demo link */}
        <div className="text-center">
          <button
            type="button"
            onClick={handleDemo}
            disabled={submitting}
            className="text-sm font-medium text-emerald-600 hover:text-emerald-700 disabled:opacity-50"
          >
            Try Demo Instead
          </button>
        </div>

        {/* Register link */}
        <p className="text-center text-sm text-slate-500">
          Don't have an account?{" "}
          <Link
            to="/register"
            className="font-medium text-[#102a43] hover:text-emerald-600"
          >
            Create Account
          </Link>
        </p>
      </div>
    </div>
  );
}
