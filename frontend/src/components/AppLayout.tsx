import { useState } from "react";
import { Outlet, useOutletContext } from "react-router-dom";
import Sidebar from "./Sidebar";
import BottomNav from "./BottomNav";
import VoiceCopilot, { VoiceFab } from "./VoiceCopilot";

interface VoiceContext {
  openVoice: () => void;
}

export function AppLayout() {
  const [voiceOpen, setVoiceOpen] = useState(false);

  const openVoice = () => setVoiceOpen(true);
  const closeVoice = () => setVoiceOpen(false);

  return (
    <div className="min-h-screen bg-navy-50">
      {/* Desktop Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <main className="lg:ml-64 min-h-screen">
        <div className="max-w-4xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <Outlet context={{ openVoice } satisfies VoiceContext} />
        </div>
      </main>

      {/* Voice Copilot FAB + Panel */}
      {!voiceOpen && <VoiceFab onClick={openVoice} />}
      <VoiceCopilot open={voiceOpen} onClose={closeVoice} />

      {/* Mobile Bottom Nav */}
      <BottomNav onVoiceOpen={openVoice} />
    </div>
  );
}

export function useVoice(): VoiceContext {
  return useOutletContext<VoiceContext>();
}
