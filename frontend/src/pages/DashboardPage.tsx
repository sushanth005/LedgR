import React from "react";
import { useNavigate } from "react-router-dom";
import {
  TrendingUp,
  Banknote,
  Smartphone,
  AlertCircle,
  Mic,
  CreditCard,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { useAuth } from "../contexts/AuthContext";
import { useApi } from "@/hooks/useApi";
import { api } from "@/api";
import { formatPaiseShort, kindLabel } from "@/lib/utils";
import { LoadingSpinner } from "@/components/LoadingSpinner";
import { ErrorState } from "@/components/ErrorState";

/* ------------------------------------------------------------------ */
/*  Metric card                                                        */
/* ------------------------------------------------------------------ */

interface MetricCardProps {
  label: string;
  value: number; // paise
  icon: React.ElementType;
  color: "emerald" | "blue" | "purple" | "amber";
  loading?: boolean;
}

const colorMap = {
  emerald: {
    bg: "bg-emerald-50",
    icon: "text-emerald-500",
    ring: "ring-emerald-200",
  },
  blue: { bg: "bg-blue-50", icon: "text-blue-500", ring: "ring-blue-200" },
  purple: {
    bg: "bg-purple-50",
    icon: "text-purple-500",
    ring: "ring-purple-200",
  },
  amber: {
    bg: "bg-amber-50",
    icon: "text-amber-600",
    ring: "ring-amber-200",
  },
} as const;

function MetricCard({ label, value, icon: Icon, color, loading }: MetricCardProps) {
  const c = colorMap[color];

  if (loading) {
    return (
      <div className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100 animate-pulse">
        <div className="h-4 w-20 rounded bg-slate-200" />
        <div className="mt-3 h-7 w-24 rounded bg-slate-200" />
      </div>
    );
  }

  return (
    <div className={`rounded-xl bg-white p-4 shadow-sm ring-1 ${c.ring}`}>
      <div className="flex items-center gap-2">
        <div
          className={`flex h-8 w-8 items-center justify-center rounded-lg ${c.bg}`}
        >
          <Icon className={`h-4 w-4 ${c.icon}`} />
        </div>
        <span className="text-xs font-medium text-slate-500">{label}</span>
      </div>
      <p className="mt-2 text-xl font-bold text-[#102a43]">
        {formatPaiseShort(value)}
      </p>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  Dashboard page                                                     */
/* ------------------------------------------------------------------ */

export function DashboardPage() {
  const navigate = useNavigate();
  const { session } = useAuth();

  const {
    data: dashboard,
    loading,
    error,
    refetch,
  } = useApi(() => api.getDashboard());

  /* ---- Error state ---- */
  if (error) {
    return <ErrorState message={error} onRetry={refetch} />;
  }

  /* ---- Chart data (only when loaded) ---- */
  const chartData =
    dashboard && (dashboard.cash_collected_paise || dashboard.upi_collected_paise)
      ? [
          {
            name: kindLabel("cash"),
            amount: dashboard.cash_collected_paise / 100,
          },
          {
            name: kindLabel("upi"),
            amount: dashboard.upi_collected_paise / 100,
          },
        ]
      : null;

  return (
    <div className="min-h-screen bg-slate-50 pb-24">
      {/* Header */}
      <header className="bg-gradient-to-r from-[#102a43] to-[#243b53] px-5 pb-6 pt-6">
        <p className="text-xs text-emerald-300 font-medium">Welcome back</p>
        <h1 className="mt-0.5 text-xl font-bold text-white truncate">
          {session?.business_name ?? "My Business"}
        </h1>
      </header>

      <main className="mx-auto max-w-lg px-4 -mt-3 space-y-6">
        {/* Metric cards – 2×2 grid on mobile, 4-col on desktop */}
        <section className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <MetricCard
            label="Total Sales"
            value={dashboard?.sales_paise ?? 0}
            icon={TrendingUp}
            color="emerald"
            loading={loading}
          />
          <MetricCard
            label="Cash Collected"
            value={dashboard?.cash_collected_paise ?? 0}
            icon={Banknote}
            color="blue"
            loading={loading}
          />
          <MetricCard
            label="UPI Recorded"
            value={dashboard?.upi_collected_paise ?? 0}
            icon={Smartphone}
            color="purple"
            loading={loading}
          />
          <MetricCard
            label="Outstanding Credit"
            value={dashboard?.outstanding_paise ?? 0}
            icon={AlertCircle}
            color="amber"
            loading={loading}
          />
        </section>

        {/* Cash vs UPI bar chart */}
        {!loading && chartData && (
          <section className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100">
            <h2 className="mb-3 text-sm font-semibold text-[#102a43]">
              Cash vs UPI Breakdown
            </h2>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis
                  dataKey="name"
                  tick={{ fontSize: 12 }}
                  tickLine={false}
                  axisLine={false}
                />
                <YAxis
                  tick={{ fontSize: 12 }}
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={(v: number) => `₹${v}`}
                />
                <Tooltip
                  formatter={(v: number) => [`₹${v.toLocaleString("en-IN")}`, "Amount"]}
                />
                <Bar dataKey="amount" fill="#10b981" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </section>
        )}

        {/* Quick actions */}
        <section className="grid grid-cols-2 gap-3">
          <button
            onClick={() => navigate("/voice")}
            className="flex min-h-[52px] items-center justify-center gap-2 rounded-xl bg-emerald-500 px-4 py-3 text-base font-semibold text-white shadow-sm active:scale-95 transition-transform"
          >
            <Mic className="h-5 w-5" />
            New Sale
          </button>
          <button
            onClick={() => navigate("/voice?mode=payment")}
            className="flex min-h-[52px] items-center justify-center gap-2 rounded-xl bg-[#102a43] px-4 py-3 text-base font-semibold text-white shadow-sm active:scale-95 transition-transform"
          >
            <CreditCard className="h-5 w-5" />
            Record Payment
          </button>
        </section>
      </main>
    </div>
  );
}
