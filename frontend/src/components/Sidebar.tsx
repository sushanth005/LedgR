import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import { useLocation, useNavigate } from "react-router-dom";
import { LayoutDashboard, Receipt, Users, LogOut } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";

const links = [
  { label: "Dashboard", icon: LayoutDashboard, path: "/dashboard" },
  { label: "Transactions", icon: Receipt, path: "/transactions" },
  { label: "Simulated SMS", icon: Receipt, path: "/reconciliation" },
  { label: "Settings", icon: Receipt, path: "/settings" },
  { label: "Inventory", icon: Receipt, path: "/inventory" },
  { label: "Customers", icon: Users, path: "/customers" },
] as const;

export default function Sidebar() {
  const { label } = useInterfaceLanguage();
  const location = useLocation();
  const navigate = useNavigate();
  const { session, logout } = useAuth();

  return (
    <aside className="fixed inset-y-0 left-0 z-20 hidden lg:flex lg:w-64 flex-col bg-[#102a43] text-white">
      {/* Brand */}
      <div className="px-6 py-6 border-b border-white/10">
        <h1 className="text-xl font-bold tracking-tight">
          Ledg<span className="text-[#10b981]">R</span>
        </h1>
        <p className="text-xs text-[#d9e2ec] mt-0.5">
          Voice-first shopkeeper ledger
        </p>
      </div>

      {/* Nav links */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {links.map((link) => {
          const active = location.pathname.startsWith(link.path);
          const Icon = link.icon;
          return (
            <button
              key={link.path}
              type="button"
              onClick={() => navigate(link.path)}
              className={`w-full flex items-center gap-3 px-3 min-h-[48px] rounded-xl text-sm font-medium transition-colors ${
                active
                  ? "bg-[#10b981] text-white"
                  : "text-[#bcccdc] hover:bg-[#243b53] hover:text-white"
              }`}
            >
              <Icon size={20} />
              {label(link.label)}
            </button>
          );
        })}
      </nav>

      {/* Bottom session info */}
      <div className="px-4 py-4 border-t border-white/10 space-y-3">
        {session && (
          <div className="flex items-center gap-2">
            <span className="text-sm font-medium text-white truncate">
              {session.business_name}
            </span>
            {session.is_demo && (
              <span className="text-[10px] font-semibold uppercase tracking-wider bg-amber-500/20 text-amber-300 rounded-full px-2 py-0.5">
                Demo
              </span>
            )}
          </div>
        )}
        <button
          type="button"
          onClick={logout}
          className="w-full flex items-center gap-2 min-h-[48px] px-3 rounded-xl text-sm text-[#bcccdc] hover:bg-[#243b53] hover:text-white transition-colors"
        >
          <LogOut size={18} />
          {label("Logout")}
        </button>
      </div>
    </aside>
  );
}
