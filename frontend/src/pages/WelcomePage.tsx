import React from "react";
import { useNavigate } from "react-router-dom";
import { Mic, BarChart3, Users } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";

const features = [
  {
    icon: Mic,
    title: "Voice-First",
    description: "Record sales in your language — just speak naturally.",
  },
  {
    icon: BarChart3,
    title: "Live Dashboard",
    description: "See today's sales, collections, and credit at a glance.",
  },
  {
    icon: Users,
    title: "Customer Khata",
    description: "Track credit and payments for every customer.",
  },
] as const;

export function WelcomePage() {
  const navigate = useNavigate();
  const { startDemo, error } = useAuth();

  return (
    <div className="flex min-h-screen flex-col bg-gradient-to-b from-[#102a43] via-[#1a3a5c] to-[#243b53] text-white">
      {/* Hero */}
      <div className="flex flex-1 flex-col items-center justify-center px-6 pt-16 pb-8 text-center">
        {/* Logo area */}
        <div className="mb-2 flex h-20 w-20 items-center justify-center rounded-2xl bg-emerald-500 shadow-lg shadow-emerald-500/30">
          <span className="text-3xl font-extrabold tracking-tight">L</span>
        </div>

        <h1 className="mt-4 text-4xl font-extrabold tracking-tight">LedgR</h1>

        <p className="mt-3 max-w-xs text-base text-emerald-300 font-medium">
          Your Shop. Your Voice. Your Ledger.
        </p>
      </div>

      {/* Feature highlights */}
      <div className="mx-auto grid w-full max-w-md gap-4 px-6 pb-8">
        {features.map(({ icon: Icon, title, description }) => (
          <div
            key={title}
            className="flex items-start gap-4 rounded-xl bg-white/10 p-4 backdrop-blur-sm"
          >
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-emerald-500/20">
              <Icon className="h-5 w-5 text-emerald-400" />
            </div>
            <div>
              <h3 className="text-sm font-semibold">{title}</h3>
              <p className="mt-0.5 text-xs text-slate-300">{description}</p>
            </div>
          </div>
        ))}
      </div>

      {/* CTA area */}
      <div className="mx-auto flex w-full max-w-md flex-col items-center gap-4 px-6 pb-10">
        <button
          onClick={() => startDemo()}
          className="w-full min-h-[52px] rounded-xl bg-emerald-500 px-6 py-3.5 text-lg font-bold text-white shadow-lg shadow-emerald-500/30 active:scale-[0.97] transition-transform"
        >
          Try Demo
        </button>

        <button type="button" onClick={() => startDemo(true)}
          className="min-h-[44px] px-4 font-medium text-emerald-300">
          Load Sample Shop Data
        </button>
        {error && <p role="alert" className="text-sm text-white">{error}</p>}

        <div className="flex items-center gap-6 text-sm">
          <button
            onClick={() => navigate("/login")}
            className="min-h-[48px] px-4 font-medium text-emerald-300 hover:text-white transition-colors"
          >
            Sign In
          </button>
          <span className="text-slate-500">•</span>
          <button
            onClick={() => navigate("/register")}
            className="min-h-[48px] px-4 font-medium text-emerald-300 hover:text-white transition-colors"
          >
            Register
          </button>
        </div>
      </div>
    </div>
  );
}
