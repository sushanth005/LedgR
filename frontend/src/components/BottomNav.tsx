import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { LayoutDashboard, Receipt, Mic, Users, Menu, LogOut, X } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";

interface BottomNavProps {
  onVoiceOpen: () => void;
}

const navItems = [
  { label: "Home", icon: LayoutDashboard, path: "/dashboard" },
  { label: "Transactions", icon: Receipt, path: "/transactions" },
  { label: "Voice", icon: Mic, path: "__voice__" },
  { label: "Customers", icon: Users, path: "/customers" },
  { label: "More", icon: Menu, path: "__more__" },
] as const;

export default function BottomNav({ onVoiceOpen }: BottomNavProps) {
  const { label } = useInterfaceLanguage();
  const location = useLocation();
  const navigate = useNavigate();
  const { session, logout } = useAuth();
  const [moreOpen, setMoreOpen] = useState(false);

  return (
    <>
      {moreOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/30 backdrop-blur-xs lg:hidden"
          onClick={() => setMoreOpen(false)}
        >
          <div
            className="absolute inset-x-4 bottom-20 rounded-2xl bg-white p-4 shadow-xl border border-navy-100 space-y-3"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between border-b border-navy-100 pb-3">
              <div>
                <p className="text-sm font-bold text-navy-900">{session?.business_name || "LedgR"}</p>
                <p className="text-xs text-navy-500">
                  {session?.is_demo ? "Demo Workspace" : "Merchant Workspace"} • {session?.timezone || "Asia/Kolkata"}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setMoreOpen(false)}
                className="min-w-[44px] min-h-[44px] rounded-xl flex items-center justify-center text-navy-500 hover:bg-navy-50"
                aria-label="Close menu"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <button type="button" className="min-h-11 w-full rounded-lg border"
              onClick={() => { setMoreOpen(false); navigate("/reconciliation"); }}>
              {label("Simulated SMS")}
            </button>
            <button type="button" className="min-h-11 w-full rounded-lg border"
              onClick={() => { setMoreOpen(false); navigate("/inventory"); }}>{label("Inventory")}</button>
            <button type="button" className="min-h-11 w-full rounded-lg border"
              onClick={() => { setMoreOpen(false); navigate("/settings"); }}>{label("Settings")}</button>
            <button
              type="button"
              onClick={() => {
                setMoreOpen(false);
                logout();
              }}
              className="w-full min-h-[48px] rounded-xl bg-navy-900 text-white text-sm font-semibold flex items-center justify-center gap-2 hover:bg-navy-800"
            >
              <LogOut className="w-4 h-4" />
              {label("Logout")}
            </button>
          </div>
        </div>
      )}

      <nav className="fixed inset-x-0 bottom-0 z-20 bg-white border-t border-[#243b53]/10 shadow-[0_-2px_10px_rgba(0,0,0,0.05)] lg:hidden pb-[env(safe-area-inset-bottom)]">
        <div className="flex items-end justify-around px-1">
          {navItems.map((item) => {
            const isVoice = item.path === "__voice__";
            const isMore = item.path === "__more__";
            const isActive =
              !isVoice && !isMore && location.pathname.startsWith(item.path);
            const Icon = item.icon;

            if (isVoice) {
              return (
                <button
                  key="voice"
                  type="button"
                  onClick={onVoiceOpen}
                  className="flex flex-col items-center justify-center -mt-4"
                  aria-label="Open Voice Copilot"
                >
                  <span className="w-14 h-14 rounded-full bg-[#10b981] text-white shadow-lg shadow-[#10b981]/30 flex items-center justify-center">
                    <Mic size={24} />
                  </span>
                  <span className="text-[10px] mt-0.5 font-medium text-[#10b981]">
                    {label("Voice")}
                  </span>
                </button>
              );
            }

            return (
              <button
                key={label(item.label)}
                type="button"
                onClick={() => {
                  if (isMore) {
                    setMoreOpen((v) => !v);
                    return;
                  }
                  setMoreOpen(false);
                  navigate(item.path);
                }}
                className={`flex flex-col items-center justify-center min-w-[48px] min-h-[48px] py-1.5 ${
                  isActive || (isMore && moreOpen) ? "text-[#10b981]" : "text-[#243b53]/50"
                }`}
                aria-label={label(item.label)}
              >
                <Icon size={22} />
                <span className="text-[10px] mt-0.5 font-medium">
                  {label(item.label)}
                </span>
              </button>
            );
          })}
        </div>
      </nav>
    </>
  );
}
