import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import React from "react";
import { Link } from "react-router-dom";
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
import { formatPaiseShort, formatQuantity } from "@/lib/utils";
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
  const { label } = useInterfaceLanguage();
  const { session, resetDemo } = useAuth();
  const [resetStatus, setResetStatus] = React.useState("");
  const [resetting, setResetting] = React.useState(false);
  async function reset() {
    if (!window.confirm("Start a fresh demo workspace? This ends access to the current demo.")) return;
    setResetStatus("");
    setResetting(true);
    try {
      await resetDemo();
    } catch {
      setResetStatus("Could not reset the demo. Try again.");
    } finally {
      setResetting(false);
    }
  }
  const { refreshVersion, openVoice } = useWorkspace();
  const [from, setFrom] = React.useState("");
  const [to, setTo] = React.useState("");
  const invalidDates = Boolean(from && to && from > to);

  const {
    data: dashboard,
    loading,
    error,
    refetch,
  } = useApi(() => api.getDashboard(invalidDates ? undefined : from, invalidDates ? undefined : to),
    [refreshVersion, from, to]);

  const recent = useApi(() => dashboard ? api.getTransactions({ from: dashboard.from, to: dashboard.to, limit: 5 })
    : Promise.resolve({ items: [], next_cursor: null }),
    [refreshVersion, dashboard?.from, dashboard?.to]);
  const inventory = useApi(() => api.getInventory(), [refreshVersion]);
  const lowStock = inventory.data?.items.filter((item) =>
    item.low_threshold !== null && item.quantity <= item.low_threshold);

  if (error) {
    return <ErrorState message={error} onRetry={refetch} />;
  }

  const chartData =
    dashboard && (dashboard.cash_collected_paise || dashboard.upi_collected_paise)
      ? [
          { name: label("Cash"), amount: dashboard.cash_collected_paise / 100 },
          { name: label("UPI"), amount: dashboard.upi_collected_paise / 100 },
        ]
      : null;

  return (
    <div className="min-h-screen bg-slate-50 pb-24">
      <header className="bg-gradient-to-r from-[#102a43] to-[#243b53] rounded-2xl px-5 pb-7 pt-6">
        <p className="text-xs text-emerald-300 font-medium">{label("Welcome back")}</p>
        <h1 className="mt-0.5 text-xl font-bold text-white truncate">
          {session?.business_name ?? "My Business"}
        </h1>
        {session?.is_demo && (
          <button type="button" onClick={reset} disabled={resetting}
            className="min-h-[44px] text-sm text-emerald-300 disabled:opacity-50">
            Reset demo workspace
          </button>
        )}
        {resetStatus && <p role="alert" className="text-sm text-white">{resetStatus}</p>}
        {dashboard && (
          <p className="mt-1 text-[11px] text-slate-300">
            {dashboard.from === dashboard.to ? dashboard.from : `${dashboard.from} – ${dashboard.to}`} • {dashboard.timezone}
          </p>
        )}
      </header>

      <div className="mx-auto max-w-3xl px-2 -mt-4 space-y-5">
        <div className="flex flex-wrap gap-3 rounded-xl bg-white p-3 text-sm">
          <label>{label("From")} <input type="date" value={from} onChange={(event) => setFrom(event.target.value)} /></label>
          <label>{label("To")} <input type="date" value={to} onChange={(event) => setTo(event.target.value)} /></label>
          {invalidDates && <p role="alert">Choose a start date on or before the end date.</p>}
        </div>
        <section className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <MetricCard
            label={label("Total Sales")}
            value={dashboard?.sales_paise ?? 0}
            icon={TrendingUp}
            color="emerald"
            loading={loading}
          />
          <MetricCard
            label={label("Cash Collected")}
            value={dashboard?.cash_collected_paise ?? 0}
            icon={Banknote}
            color="blue"
            loading={loading}
          />
          <MetricCard
            label={label("UPI Recorded")}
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
            label={label("Outstanding Credit")}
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
                <span>{label(from || to ? "Expenses for selected dates" : "Today's Expenses")}</span>
              </div>
              <span className="text-sm font-bold text-[#102a43]">
                {formatPaiseShort(dashboard.expenses_paise)}
              </span>
            </div>
            <div className="rounded-xl bg-white p-3.5 shadow-sm ring-1 ring-slate-100 flex items-center justify-between">
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <Clock className="w-4 h-4 text-blue-600" />
                <span>{label("Net Cash Flow")}</span>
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
              {label("Cash vs UPI Breakdown")}
            </h2>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} tickLine={false} axisLine={false} />
                <YAxis tick={{ fontSize: 12 }} tickLine={false} axisLine={false} tickFormatter={(v: number) => `₹${v}`} />
                <Tooltip formatter={(v: number) => [`₹${v.toLocaleString("en-IN")}`, label("Amount")]} />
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
            {label("New Sale (Voice)")}
          </button>
          <button
            type="button"
            onClick={() => openVoice("Repayment ₹")}
            className="flex min-h-[52px] items-center justify-center gap-2 rounded-xl bg-[#102a43] px-4 py-3 text-base font-semibold text-white shadow-sm active:scale-95 transition-transform"
          >
            <CreditCard className="h-5 w-5" />
            {label("Record Payment")}
          </button>
        </section>
        <div className="grid gap-4 sm:grid-cols-2">
          <section className="min-w-0 rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100">
            <h2 className="font-semibold">
              <Link to="/transactions" className="inline-flex min-h-11 items-center hover:underline">{label("Recent Transactions")}</Link>
            </h2>
            {recent.error && <p role="alert">{label("Could not load this section")}</p>}
            {!loading && !recent.loading && !recent.error && recent.data?.items.length === 0 && <p>{label("No transactions in this period")}</p>}
            <ul className="divide-y text-sm">
              {!loading && !recent.loading && !recent.error && recent.data?.items.map((row) => (
                <li key={row.transaction_id} className="flex flex-wrap justify-between gap-2 py-2">
                  <span className="min-w-0 break-words">
                    {label(row.kind === "sale" ? "Sale" : row.kind === "expense" ? "Expense" : "Repayment")}
                    {row.customer_name && ` · ${row.customer_name}`}
                    {row.reversed_at && ` · ${label("Reversed")}`}
                  </span>
                  <strong>{formatPaiseShort(row.total_paise)}</strong>
                </li>
              ))}
            </ul>
          </section>
          <section className="min-w-0 rounded-xl bg-white p-4 shadow-sm ring-1 ring-slate-100">
            <h2 className="font-semibold">
              <Link to="/inventory" className="inline-flex min-h-11 items-center hover:underline">{label("Low stock")}</Link>
            </h2>
            {inventory.error && <p role="alert">{label("Could not load this section")}</p>}
            {lowStock?.length === 0 && <p>{label("No low-stock products")}</p>}
            <ul className="divide-y text-sm">
              {lowStock?.slice(0, 5).map((item) => (
                <li key={item.id} className="flex flex-wrap justify-between gap-2 py-2">
                  <span className="min-w-0 break-words">{item.display_name}</span>
                  <strong>{formatQuantity(item.quantity, item.unit)}</strong>
                </li>
              ))}
            </ul>
          </section>
        </div>
      </div>
    </div>
  );
}
