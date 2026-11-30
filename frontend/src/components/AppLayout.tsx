import { useState } from "react";
import { Outlet } from "react-router-dom";
import { WorkspaceProvider, useWorkspace } from "@/contexts/WorkspaceContext";
import { useAuth } from "@/contexts/AuthContext";
import Sidebar from "./Sidebar";
import BottomNav from "./BottomNav";
import VoiceCopilot, { VoiceFab } from "./VoiceCopilot";

function AppShell() {
  const { voiceOpen, openVoice, closeVoice } = useWorkspace();
  const [hasActiveDraft, setHasActiveDraft] = useState(false);

  return (
    <div className="min-h-screen bg-navy-50">
      {/* Desktop Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <main className="lg:ml-64 min-h-screen pb-24 lg:pb-0">
        <div className="max-w-4xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <Outlet />
        </div>
      </main>

      {/* Movable Semi-Transparent Floating Voice Copilot */}
      {!voiceOpen && <VoiceFab onClick={() => openVoice()} hasActiveDraft={hasActiveDraft} />}
      <VoiceCopilot
        open={voiceOpen}
        onClose={closeVoice}
        onDraftPresenceChange={setHasActiveDraft}
      />

      {/* Mobile Bottom Nav */}
      <BottomNav onVoiceOpen={() => openVoice()} />
    </div>
  );
}

export function AppLayout() {
  const { session } = useAuth();
  return (
    <WorkspaceProvider key={session?.business_id}>
      <AppShell />
    </WorkspaceProvider>
  );
}
