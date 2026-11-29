import { createContext, useContext, useState, useCallback, type ReactNode } from "react";

interface WorkspaceContextValue {
  refreshVersion: number;
  triggerRefresh: () => void;
  voiceOpen: boolean;
  prefillText: string | null;
  openVoice: (prefill?: string) => void;
  closeVoice: () => void;
  consumePrefill: () => void;
}

const WorkspaceContext = createContext<WorkspaceContextValue | null>(null);

export function WorkspaceProvider({ children }: { children: ReactNode }) {
  const [refreshVersion, setRefreshVersion] = useState(0);
  const [voiceOpen, setVoiceOpen] = useState(false);
  const [prefillText, setPrefillText] = useState<string | null>(null);

  const triggerRefresh = useCallback(() => {
    setRefreshVersion((v) => v + 1);
  }, []);

  const openVoice = useCallback((prefill?: string) => {
    if (prefill) setPrefillText(prefill);
    setVoiceOpen(true);
  }, []);

  const closeVoice = useCallback(() => {
    setVoiceOpen(false);
  }, []);

  const consumePrefill = useCallback(() => {
    setPrefillText(null);
  }, []);

  return (
    <WorkspaceContext.Provider
      value={{ refreshVersion, triggerRefresh, voiceOpen, prefillText, openVoice, closeVoice, consumePrefill }}
    >
      {children}
    </WorkspaceContext.Provider>
  );
}

export function useWorkspace(): WorkspaceContextValue {
  const ctx = useContext(WorkspaceContext);
  if (!ctx) throw new Error("useWorkspace must be used within WorkspaceProvider");
  return ctx;
}
