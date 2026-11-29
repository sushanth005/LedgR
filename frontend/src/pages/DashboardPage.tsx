import React from "react";
import {
  TrendingUp,
  Banknote,
  Smartphone,
  AlertCircle,
  Mic,
  CreditCard,
  Clock,
  Receipt,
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
import { useWorkspace } from "../contexts/WorkspaceContext";
import { useApi } from "@/hooks/useApi";
import { api } from "@/api";
import { formatPaiseShort, kindLabel } from "@/lib/utils";
import { ErrorState } from "@/components/ErrorState";

interface MetricCardProps {
  label: string;
  sublabel?: string;
  value: number;
  icon: React.ElementType;
  color: "emerald" | "blue" | "purple" | "amber";
  loading?: boolean;
}

const colorMap = {
  emerald: { bg: "bg-emerald-50", icon: "text-emerald-500", ring: "ring-emerald-200" },
  blue: { bg: "bg-blue-50", icon: "text-blue-500", ring: "ring-blue-200" },
  purple: { bg: "bg-purple-50", icon: "text-purple-500", ring: "ring-purple-200" },
  amber: { bg: "bg-amber-50", icon: "text-amber-600", ring: "ring-amber-200" },
} as const;

function MetricCard({ label, sublabel, value, icon: Icon, color, loading }: MetricCardProps) {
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
        <div className={`flex h-8 w-8 items-center justify-center rounded-lg ${c.bg}`}>
          <Icon className={`h-4 w-4 ${c.icon}`} />
        </div>
        <span className="text-xs font-medium text-slate-500">{label}</span>
      </div>
      <p className="mt-2 text-xl font-bold text-[#102a43]">
        {formatPaiseShort(value)}
      </p>
      {sublabel && <p className="mt-0.5 text-[11px] font-medium text-amber-700">{sublabel}</p>}
    </div>
  );
}

export function DashboardPage() {
  const { session } = useAuth();
  const { refreshVersion, openVoice } = useWorkspace();

  const {
    data: dashboard,
    loading,
    error,
    refetch,
  } = useApi(() => api.getDashboard(), [refreshVersion]);

  if (error) {
    return <ErrorState message={error} onRetry={refetch} />;
  }

  const chartData =
    dashboard && (dashboard.cash_collected_paise || dashboard.upi_collected_paise)
      ? [
          { name: kindLabel("cash"), amount: dashboard.cash_collected_paise / 100 },
          { name: kindLabel("upi"), amount: dashboard.upi_collected_paise / 100 },
        ]
      : null;

  return (
    <div className="min-h-screen bg-slate-50 pb-24">
      <header className="bg-gradient-to-r from-[#102a43] to-[#243b53] rounded-2xl px-5 pb-7 pt-6">
        <p className="text-xs text-emerald-300 font-medium">Welcome back</p>
        <h1 className="mt-0.5 text-xl font-bold text-white truncate">
          {session?.business_name ?? "My Business"}
        </h1>
        {dashboard && (
          <p className="mt-1 text-[11px] text-slate-300">
            Today ({dashboard.from}) • {dashboard.timezone}
          </p>
        )}
      </header>

      <div className="mx-auto max-w-3xl px-2 -mt-4 space-y-5">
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
            sublabel={
              dashboard && dashboard.upi_pending_paise > 0
                ? `${formatPaiseShort(dashboard.upi_pending_paise)} pending verification`
                : undefined
            }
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

        {!loading && dashboard && (
          <section className="grid grid-cols-2 gap-3">
            <div className="rounded-xl bg-white p-3.5 shadow-sm ring-1 ring-slate-100 flex items-center justify-between">
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <Receipt className="w-4 h-4 text-amber-600" />
                <span>Today&apos;s Expenses</span>
              </div>
              <span className="text-sm font-bold text-[#102a43]">
                {formatPaiseShort(dashboard.expenses_paise)}
              </span>
            </div>
            <div className="rounded-xl bg-white p-3.5 shadow-sm ring-1 ring-slate-100 flex items-center justify-between">
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <Clock className="w-4 h-4 text-blue-600" />
                <span>Net Cash Flow</span>
              </div>
              <span className="text-sm font-bold text-[#102a43]">
                {formatPaiseShort(dashboard.net_cash_paise)}
              </span>
            </div>
          </section>
        )}

        {!loading && chartData && (
          <section className="rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100">
            <h2 className="mb-3 text-sm font-semibold text-[#102a43]">
              Cash vs UPI Breakdown
            </h2>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} tickLine={false} axisLine={false} />
                <YAxis tick={{ fontSize: 12 }} tickLine={false} axisLine={false} tickFormatter={(v: number) => `₹${v}`} />
                <Tooltip formatter={(v: number) => [`₹${v.toLocaleString("en-IN")}`, "Amount"]} />
                <Bar dataKey="amount" fill="#10b981" radius={[6, 6, 0, 0]} isAnimationActive={false} />
              </BarChart>
            </ResponsiveContainer>
          </section>
        )}

        <section className="grid grid-cols-2 gap-3">
          <button
            type="button"
            onClick={() => openVoice()}
            className="flex min-h-[52px] items-center justify-center gap-2 rounded-xl bg-emerald-500 px-4 py-3 text-base font-semibold text-white shadow-sm active:scale-95 transition-transform"
          >
            <Mic className="h-5 w-5" />
            New Sale (Voice)
          </button>
          <button
            type="button"
            onClick={() => openVoice("Ramesh repayment ₹")}
            className="flex min-h-[52px] items-center justify-center gap-2 rounded-xl bg-[#102a43] px-4 py-3 text-base font-semibold text-white shadow-sm active:scale-95 transition-transform"
          >
            <CreditCard className="h-5 w-5" />
            Record Payment
          </button>
        </section>
      </div>
    </div>
  );
}
