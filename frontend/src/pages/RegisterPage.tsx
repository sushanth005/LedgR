import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";

const CATEGORIES = [
  { value: "", label: "Select business category" },
  { value: "kirana", label: "Kirana / General Store" },
  { value: "hardware", label: "Hardware" },
  { value: "repair", label: "Repair / Services" },
  { value: "wholesale", label: "Wholesale" },
  { value: "other", label: "Other" },
] as const;

export function RegisterPage() {
  const navigate = useNavigate();
  const { register, error: authError } = useAuth();

  const [form, setForm] = useState({
    display_name: "",
    business_name: "",
    category: "",
    locale: "en",
    email: "",
    password: "",
  });
  const [submitting, setSubmitting] = useState(false);

  const update = (field: string, value: string) =>
    setForm((prev) => ({ ...prev, [field]: value }));

  const isValid =
    form.display_name.trim() &&
    form.business_name.trim() &&
    form.category &&
    form.email.trim() &&
    form.password.length >= 8;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isValid) return;
    setSubmitting(true);
    try {
      await register({
        display_name: form.display_name.trim(),
        business_name: form.business_name.trim(),
        category: form.category,
        locale: form.locale,
        email: form.email.trim(),
        password: form.password,
      });
      navigate("/");
    } catch {
      // error is set by useAuth
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-6 py-10">
      <div className="w-full max-w-sm space-y-6">
        {/* Branding */}
        <div className="text-center">
          <h1 className="text-4xl font-extrabold text-[#102a43] tracking-tight">
            Ledg<span className="text-emerald-500">R</span>
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Create your account to get started
          </p>
        </div>

        {/* Error display */}
        {authError && (
          <div className="rounded-lg bg-red-50 p-3 text-center text-sm text-red-600 ring-1 ring-red-200">
            {authError}
          </div>
        )}

        {/* Registration form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Display name */}
          <div>
            <label
              htmlFor="display_name"
              className="block text-sm font-medium text-[#243b53]"
            >
              Your Name
            </label>
            <input
              id="display_name"
              type="text"
              value={form.display_name}
              onChange={(e) => update("display_name", e.target.value)}
              placeholder="Ramesh Kumar"
              required
              autoComplete="name"
              className="mt-1 w-full min-h-[48px] rounded-xl border border-slate-300 px-4 py-2.5 text-base text-[#102a43] placeholder:text-slate-400 focus:border-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            />
          </div>

          {/* Business name */}
          <div>
            <label
              htmlFor="business_name"
              className="block text-sm font-medium text-[#243b53]"
            >
              Business Name
            </label>
            <input
              id="business_name"
              type="text"
              value={form.business_name}
              onChange={(e) => update("business_name", e.target.value)}
              placeholder="Ramesh General Store"
              required
              className="mt-1 w-full min-h-[48px] rounded-xl border border-slate-300 px-4 py-2.5 text-base text-[#102a43] placeholder:text-slate-400 focus:border-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            />
          </div>

          {/* Category */}
          <div>
            <label
              htmlFor="category"
              className="block text-sm font-medium text-[#243b53]"
            >
              Business Category
            </label>
            <select
              id="category"
              value={form.category}
              onChange={(e) => update("category", e.target.value)}
              required
              className="mt-1 w-full min-h-[48px] rounded-xl border border-slate-300 px-4 py-2.5 text-base text-[#102a43] focus:border-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-100 bg-white"
            >
              {CATEGORIES.map((cat) => (
                <option key={cat.value} value={cat.value} disabled={!cat.value}>
                  {cat.label}
                </option>
              ))}
            </select>
          </div>

          <label className="block text-sm font-medium text-[#243b53]">
            Preferred language
            <select value={form.locale} onChange={(event) => update("locale", event.target.value)}
              className="mt-1 w-full min-h-[48px] rounded-xl border border-slate-300 bg-white px-4">
              <option value="en">English</option>
              <option value="te">తెలుగు</option>
              <option value="hi">हिन्दी</option>
            </select>
          </label>

          {/* Email */}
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
              value={form.email}
              onChange={(e) => update("email", e.target.value)}
              placeholder="you@example.com"
              required
              autoComplete="email"
              className="mt-1 w-full min-h-[48px] rounded-xl border border-slate-300 px-4 py-2.5 text-base text-[#102a43] placeholder:text-slate-400 focus:border-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            />
          </div>

          {/* Password */}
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
              value={form.password}
              onChange={(e) => update("password", e.target.value)}
              placeholder="Min 8 characters"
              required
              minLength={8}
              autoComplete="new-password"
              className="mt-1 w-full min-h-[48px] rounded-xl border border-slate-300 px-4 py-2.5 text-base text-[#102a43] placeholder:text-slate-400 focus:border-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            />
          </div>

          {/* Submit */}
          <button
            type="submit"
            disabled={submitting || !isValid}
            className="w-full min-h-[48px] rounded-xl bg-emerald-500 px-4 py-3 text-base font-semibold text-white shadow-sm active:scale-[0.98] transition-transform disabled:opacity-50"
          >
            {submitting ? "Creating account…" : "Create Account"}
          </button>
        </form>

        {/* Login link */}
        <p className="text-center text-sm text-slate-500">
          Already have an account?{" "}
          <Link
            to="/login"
            className="font-medium text-[#102a43] hover:text-emerald-600"
          >
            Sign In
          </Link>
        </p>
      </div>
    </div>
  );
}
