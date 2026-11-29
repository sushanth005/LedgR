import { useLocation, useNavigate } from "react-router-dom";
import { LayoutDashboard, Receipt, Mic, Users, Menu } from "lucide-react";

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
  const location = useLocation();
  const navigate = useNavigate();

  return (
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
                  Voice
                </span>
              </button>
            );
          }

          return (
            <button
              key={item.label}
              type="button"
              onClick={() => {
                if (isMore) {
                  // Could open a menu; for now navigate to logout or similar
                  return;
                }
                navigate(item.path);
              }}
              className={`flex flex-col items-center justify-center min-w-[48px] min-h-[48px] py-1.5 ${
                isActive ? "text-[#10b981]" : "text-[#243b53]/50"
              }`}
              aria-label={item.label}
            >
              <Icon size={22} />
              <span className="text-[10px] mt-0.5 font-medium">
                {item.label}
              </span>
            </button>
          );
        })}
      </div>
    </nav>
  );
}
