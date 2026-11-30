import { useState, useRef, useEffect, useCallback, useMemo } from "react";
import {
  Mic, Send, AlertCircle, Loader2, ChevronDown,
  Maximize2, Minimize2, Volume2, VolumeX, WifiOff,
  GripHorizontal, RotateCcw, Sparkles, Keyboard, RefreshCw, AlertTriangle, CheckCircle2,
} from "lucide-react";
import { api, ApiClientError } from "@/api";
import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import { useAuth } from "@/contexts/AuthContext";
import { useWorkspace } from "@/contexts/WorkspaceContext";
import {
  idempotencyKey, formatPaiseShort, formatQuantity, kindLabel, isExplicitApprovalPhrase,
} from "@/lib/utils";
import { getWisprGuide, SAMPLE_TRANSCRIPTS } from "@/lib/wisprFlow";
import { voiceLabels } from "@/lib/voiceLabels";
import { speakUtterance, stopSpeaking } from "@/lib/tts";
import {
  loadVoiceState, saveVoiceState, loadWidgetPosition, saveWidgetPosition,
  loadTtsEnabled, saveTtsEnabled,
  type VoiceFeedEntry, type PendingConfirmation, type WidgetPosition,
} from "@/lib/draftStorage";
import { DraftPreviewCard } from "./voice/DraftPreviewCard";
import { InquiryCard } from "./voice/InquiryCard";
import type { Draft, Inquiry, Receipt } from "@/types";

export type VoiceInteractionState =
  | "ready"
  | "awaiting_dictation"
  | "transcript_received"
  | "processing"
  | "clarification_required"
  | "awaiting_confirmation"
  | "saving"
  | "saved"
  | "offline"
  | "error";

const STATE_BADGE: Record<VoiceInteractionState, { label: string; cls: string }> = {
  ready: { label: "Ready", cls: "bg-navy-100 text-navy-700" },
  awaiting_dictation: { label: "Awaiting dictation", cls: "bg-emerald-100 text-emerald-800" },
  transcript_received: { label: "Transcript received", cls: "bg-blue-100 text-blue-800" },
  processing: { label: "Processing…", cls: "bg-blue-100 text-blue-800" },
  clarification_required: { label: "Clarification required", cls: "bg-amber-100 text-amber-800" },
  awaiting_confirmation: { label: "Awaiting confirmation", cls: "bg-emerald-100 text-emerald-800" },
  saving: { label: "Saving…", cls: "bg-blue-100 text-blue-800" },
  saved: { label: "Successfully saved", cls: "bg-emerald-100 text-emerald-800" },
  offline: { label: "Offline / unavailable", cls: "bg-amber-100 text-amber-900" },
  error: { label: "Error recovery", cls: "bg-red-100 text-red-800" },
};

function stateForDraft(d: Draft): VoiceInteractionState {
  if (d.status === "clarification_required" || d.status === "awaiting_confirmation") {
    return d.status;
  }
  return d.status === "committed" ? "saved" : "ready";
}

function clampPosition(pos: WidgetPosition, width: number, height: number): WidgetPosition {
  if (typeof window === "undefined") return pos;
  const maxX = Math.max(12, window.innerWidth - width - 12);
  const maxY = Math.max(12, window.innerHeight - height - 12);
  return {
    x: Math.min(Math.max(12, pos.x), maxX),
    y: Math.min(Math.max(12, pos.y), maxY),
  };
}

function defaultFabPosition(): WidgetPosition {
  if (typeof window === "undefined") return { x: 24, y: 24 };
  const isMobile = window.innerWidth < 1024;
  return {
    x: Math.max(12, window.innerWidth - 128),
    y: Math.max(12, window.innerHeight - (isMobile ? 148 : 80)),
  };
}

function defaultPanelPosition(): WidgetPosition {
  if (typeof window === "undefined") return { x: 24, y: 24 };
  const w = Math.min(window.innerWidth - 24, 410);
  const h = Math.min(window.innerHeight - 32, 580);
  return {
    x: Math.max(12, window.innerWidth - w - 20),
    y: Math.max(12, window.innerHeight - h - (window.innerWidth < 1024 ? 84 : 20)),
  };
}

// ---------------------------------------------------------------------------
// Draggable Semi-Transparent Floating Trigger Pill
// ---------------------------------------------------------------------------
export function VoiceFab({
  onClick,
  hasActiveDraft,
}: {
  onClick: () => void;
  hasActiveDraft?: boolean;
}) {
  const [pos, setPos] = useState<WidgetPosition>(() => loadWidgetPosition() || defaultFabPosition());
  const dragRef = useRef<{
    pointerId: number;
    startClientX: number;
    startClientY: number;
    startX: number;
    startY: number;
    moved: boolean;
  } | null>(null);

  useEffect(() => {
    const onResize = () => {
      setPos((p) => {
        if (loadWidgetPosition() === null) return defaultFabPosition();
        return clampPosition(p, 116, 56);
      });
    };
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  const clamped = clampPosition(pos, 116, 56);

  return (
    <button
      type="button"
      style={{ left: clamped.x, top: clamped.y }}
      onPointerDown={(e) => {
        (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
        dragRef.current = {
          pointerId: e.pointerId,
          startClientX: e.clientX,
          startClientY: e.clientY,
          startX: clamped.x,
          startY: clamped.y,
          moved: false,
        };
      }}
      onPointerMove={(e) => {
        const d = dragRef.current;
        if (!d || d.pointerId !== e.pointerId) return;
        const dx = e.clientX - d.startClientX;
        const dy = e.clientY - d.startClientY;
        if (!d.moved && Math.hypot(dx, dy) > 6) d.moved = true;
        if (d.moved) {
          const next = clampPosition({ x: d.startX + dx, y: d.startY + dy }, 116, 56);
          setPos(next);
        }
      }}
      onPointerUp={(e) => {
        const d = dragRef.current;
        dragRef.current = null;
        if (!d) return;
        if (d.moved) {
          saveWidgetPosition(clampPosition(pos, 116, 56));
        } else {
          onClick();
        }
      }}
      onClick={(e) => {
        if (e.detail === 0) onClick();
      }}
      aria-label="Open Voice Copilot (drag to move)"
      className="fixed z-30 touch-none select-none min-h-[52px] px-4 rounded-full bg-emerald-600/90 backdrop-blur-md text-white shadow-lg shadow-navy-950/20 border border-white/25 flex items-center gap-2 hover:bg-emerald-600 active:scale-95 transition-transform cursor-grab active:cursor-grabbing"
    >
      <Mic className="w-5 h-5 shrink-0" />
      <span className="text-sm font-semibold">Voice</span>
      {hasActiveDraft && (
        <span
          className="w-2.5 h-2.5 rounded-full bg-amber-300 ring-2 ring-emerald-700"
          title="Unfinished draft saved"
        />
      )}
    </button>
  );
}

// ---------------------------------------------------------------------------
// Main Floating Voice Copilot Widget
// ---------------------------------------------------------------------------
interface VoiceCopilotProps {
  open: boolean;
  onClose: () => void;
  onDraftPresenceChange?: (hasDraft: boolean) => void;
}

export default function VoiceCopilot({ open, onClose, onDraftPresenceChange }: VoiceCopilotProps) {
  const { session } = useAuth();
  const { triggerRefresh, prefillText, consumePrefill } = useWorkspace();
  const businessId = session?.business_id || "";
  const wispr = useMemo(() => getWisprGuide(), []);

  // Interaction & data state
  const [uiState, setUiState] = useState<VoiceInteractionState>("ready");
  const [transcript, setTranscript] = useState("");
  const [draft, setDraft] = useState<Draft | null>(null);
  const [inquiry, setInquiry] = useState<Inquiry | null>(null);
  const [receipt, setReceipt] = useState<Receipt | null>(null);
  const [feed, setFeed] = useState<VoiceFeedEntry[]>([]);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [errorCode, setErrorCode] = useState<string | null>(null);
  const [pendingConfirm, setPendingConfirm] = useState<PendingConfirmation | null>(null);
  const [replaceMode, setReplaceMode] = useState(false);
  const [localePref, setLocalePref] = useState<"auto" | "en-IN" | "hi-IN" | "te-IN">("auto");
  const { locale: interfaceLocale } = useInterfaceLanguage();
  const labels = voiceLabels[`${interfaceLocale}-IN`];
  const [isOnline, setIsOnline] = useState(() => (typeof navigator === "undefined" ? true : navigator.onLine));
  const [ttsEnabled, setTtsEnabled] = useState(() => loadTtsEnabled());
  const [ttsNotice, setTtsNotice] = useState<string | null>(null);
  const [expanded, setExpanded] = useState(false);
  const [showSamples, setShowSamples] = useState(false);
  const [showWisprHelp, setShowWisprHelp] = useState(true);
  const [hydrated, setHydrated] = useState(false);
  const [restoreDraftId, setRestoreDraftId] = useState<string | null>(null);
  const [restoreAttempt, setRestoreAttempt] = useState(0);

  // Movable panel position
  const [panelPos, setPanelPos] = useState<WidgetPosition>(() => loadWidgetPosition() || defaultPanelPosition());
  const dragRef = useRef<{
    pointerId: number;
    startClientX: number;
    startClientY: number;
    startX: number;
    startY: number;
  } | null>(null);

  const panelRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const autoCollapseTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const confirmInFlight = useRef(false);

  // Track online/offline status
  useEffect(() => {
    const goOnline = () => setIsOnline(true);
    const goOffline = () => setIsOnline(false);
    window.addEventListener("online", goOnline);
    window.addEventListener("offline", goOffline);
    return () => {
      window.removeEventListener("online", goOnline);
      window.removeEventListener("offline", goOffline);
    };
  }, []);

  // Notify parent when unfinished draft presence changes
  useEffect(() => {
    const active = Boolean(
      (draft && (draft.status === "awaiting_confirmation" || draft.status === "clarification_required")) ||
      transcript.trim() ||
      pendingConfirm || restoreDraftId,
    );
    onDraftPresenceChange?.(active);
  }, [draft, transcript, pendingConfirm, restoreDraftId, onDraftPresenceChange]);

  // Helper to speak backend speech text honestly
  const deliverSpeech = useCallback(
    (text?: string, locale?: string) => {
      if (!text) return;
      const res = speakUtterance(text, locale || "en-IN", ttsEnabled, (note) => setTtsNotice(note));
      setTtsNotice(res.note || null);
    },
    [ttsEnabled],
  );

  // Hydrate unfinished draft & state from IndexedDB when workspace changes
  useEffect(() => {
    let active = true;
    setHydrated(false);
    if (!businessId) return;

    loadVoiceState(businessId).then((saved) => {
      if (!active) return;
      if (!saved) {
        setDraft(null);
        setTranscript("");
        setFeed([]);
        setReplaceMode(false);
        setPendingConfirm(null);
        setRestoreDraftId(null);
        setUiState("ready");
        setHydrated(true);
        return;
      }

      setTranscript(saved.transcriptText || "");
      setReplaceMode(Boolean(saved.replaceMode));
      setLocalePref(saved.localePref || "auto");
      setFeed(saved.feed || []);
      setPendingConfirm(saved.pendingConfirmation || null);
      setDraft(null);
      setRestoreDraftId(saved.draftId);
      setUiState("ready");
      setHydrated(true);
    });

    return () => {
      active = false;
    };
  }, [businessId]);

  useEffect(() => {
    if (!hydrated || !restoreDraftId || !isOnline) return;
    let active = true;
    setUiState("processing");
    api.getDraft(restoreDraftId).then((live) => {
      if (!active) return;
      if (live.status === "awaiting_confirmation" || live.status === "clarification_required") {
        setDraft(live);
        setUiState(live.status);
      } else {
        setUiState("ready");
      }
      setRestoreDraftId(null);
      setErrorMsg(null);
      setErrorCode(null);
    }).catch((error) => {
      if (!active) return;
      if (error instanceof ApiClientError && error.code === "not_found") {
        setRestoreDraftId(null);
        setUiState("ready");
      } else {
        setErrorCode("draft_restore_failed");
        setErrorMsg("Could not restore your draft. Retry when the server is reachable.");
        setUiState("error");
      }
    });
    return () => { active = false; };
  }, [hydrated, businessId, restoreDraftId, restoreAttempt, isOnline]);

  const persistedState = useMemo(() => ({
      businessId,
      draftId: restoreDraftId ?? (
        draft && (draft.status === "awaiting_confirmation" || draft.status === "clarification_required")
          ? draft.id
          : null
      ),
      transcriptText: transcript,
      replaceMode,
      localePref,
      feed: feed.slice(-20),
      pendingConfirmation: pendingConfirm,
  }), [businessId, draft, restoreDraftId, transcript, replaceMode, localePref, feed, pendingConfirm]);

  // Record the same approval payload before sending it so a reload can replay it.
  useEffect(() => {
    if (hydrated && businessId) {
      void saveVoiceState({ ...persistedState, updatedAt: Date.now() });
    }
  }, [hydrated, businessId, persistedState]);

  // Handle prefill when triggered from Dashboard / Customer detail buttons
  useEffect(() => {
    if (open && prefillText) {
      setTranscript(prefillText);
      consumePrefill();
      setTimeout(() => inputRef.current?.focus(), 80);
    }
  }, [open, prefillText, consumePrefill]);

  // Focus input when opened
  useEffect(() => {
    if (open) {
      if (autoCollapseTimer.current) {
        clearTimeout(autoCollapseTimer.current);
        autoCollapseTimer.current = null;
      }
      const focusTimer = setTimeout(() => {
        inputRef.current?.focus();
        setUiState((state) => state === "ready" ? "awaiting_dictation" : state);
      }, 80);
      return () => clearTimeout(focusTimer);
    }
  }, [open]);

  // Track viewport size so compact panel width/height adapts immediately on resize
  const [viewport, setViewport] = useState(() => ({
    w: typeof window !== "undefined" ? window.innerWidth : 1280,
    h: typeof window !== "undefined" ? window.innerHeight : 800,
  }));

  // Keep panel clamped on resize AND when dynamic content grows panel height
  useEffect(() => {
    const updateViewport = () => {
      setViewport({ w: window.innerWidth, h: window.innerHeight });
    };
    window.addEventListener("resize", updateViewport);
    return () => window.removeEventListener("resize", updateViewport);
  }, []);

  useEffect(() => {
    if (!open || expanded) return;
    const clampToRenderedSize = () => {
      const w = Math.min(window.innerWidth - 24, 410);
      const h = panelRef.current?.offsetHeight || 460;
      setPanelPos((p) => clampPosition(p, w, h));
    };
    clampToRenderedSize();
    const ro = typeof ResizeObserver !== "undefined" && panelRef.current
      ? new ResizeObserver(clampToRenderedSize)
      : null;
    if (ro && panelRef.current) ro.observe(panelRef.current);
    return () => {
      ro?.disconnect();
    };
  }, [open, expanded, viewport]);

  useEffect(() => {
    return () => {
      if (autoCollapseTimer.current) clearTimeout(autoCollapseTimer.current);
    };
  }, []);

  const appendFeed = useCallback((role: "user" | "assistant", text: string, locale?: string) => {
    setFeed((prev) => [
      ...prev.slice(-19),
      { id: `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`, role, text, locale, timestamp: Date.now() },
    ]);
  }, []);

  const focusDictationInput = useCallback(() => {
    inputRef.current?.focus();
    setErrorMsg(null);
    if (!draft && isOnline) setUiState("awaiting_dictation");
  }, [draft, isOnline]);

  // Execute confirmation with idempotency key & automatic refresh
  const runConfirm = useCallback(
    async (payload: PendingConfirmation) => {
      if (confirmInFlight.current) return;
      confirmInFlight.current = true;
      setPendingConfirm(payload);
      setUiState("saving");
      setErrorMsg(null);
      setErrorCode(null);

      let persisted = false;
      try {
        persisted = await saveVoiceState({ ...persistedState, pendingConfirmation: payload, updatedAt: Date.now() });
        if (!isOnline) {
          setUiState("offline");
          return;
        }
        const res = await api.confirmDraft(
          payload.draftId,
          payload.revision,
          payload.approval,
          payload.idempotencyKey,
        );
        setPendingConfirm(null);
        setTranscript("");
        setDraft(null);
        setInquiry(null);
        setReplaceMode(false);
        setReceipt(res);
        setUiState("saved");
        if (res.speech) {
          appendFeed("assistant", res.speech.text, res.speech.locale);
          deliverSpeech(res.speech.text, res.speech.locale);
        } else {
          appendFeed("assistant", `Saved ${formatPaiseShort(res.total_paise)} transaction.`);
        }
        triggerRefresh();

        if (autoCollapseTimer.current) clearTimeout(autoCollapseTimer.current);
        autoCollapseTimer.current = setTimeout(() => {
          onClose();
        }, 2600);
      } catch (e) {
        if (e instanceof ApiClientError) {
          setErrorMsg(e.message);
          setErrorCode(e.code);
          if (e.status >= 400 && e.status < 500 && e.code !== "invalid_response") {
            setPendingConfirm(null);
          }
          setUiState("error");
        } else {
          // Network/lost response — retain pendingConfirm with the SAME idempotencyKey for safe retry
          setErrorMsg(persisted
            ? "Network error while saving. Retry confirmation to safely replay the exact request."
            : "Network error while saving. Browser storage is unavailable. Keep this tab open to retry confirmation.");
          setErrorCode("network_error");
          setUiState("error");
        }
      } finally {
        confirmInFlight.current = false;
      }
    },
    [isOnline, persistedState, appendFeed, deliverSpeech, triggerRefresh, onClose],
  );

  // Submit transcript (creates draft, runs turn, runs inquiry, or routes explicit transcript approval)
  const handleTranscriptSubmit = useCallback(
    async (rawText: string) => {
      const text = rawText;
      if (!text.trim() || !hydrated || restoreDraftId || pendingConfirm || confirmInFlight.current) return;

      if (autoCollapseTimer.current) {
        clearTimeout(autoCollapseTimer.current);
        autoCollapseTimer.current = null;
      }

      if (!isOnline) {
        setUiState("offline");
        setErrorMsg("You are offline. Your transcript has been preserved locally.");
        return;
      }

      setUiState("transcript_received");
      setInquiry(null);
      appendFeed("user", text);
      setErrorMsg(null);
      setErrorCode(null);
      setReceipt(null);

      // Determine whether an active draft exists
      const hasActiveDraft =
        draft && (draft.status === "awaiting_confirmation" || draft.status === "clarification_required");

      // Route explicit affirmative speech commands when draft is awaiting confirmation
      if (hasActiveDraft && draft.status === "awaiting_confirmation" && !replaceMode && isExplicitApprovalPhrase(text)) {
        await runConfirm({
          draftId: draft.id,
          revision: draft.revision,
          approval: { source: "transcript", text },
          idempotencyKey: idempotencyKey(),
        });
        return;
      }

      setUiState("processing");
      try {
        if (hasActiveDraft) {
          const result = await api.turnDraft(draft.id, draft.revision, {
            transcript: text,
            ...(replaceMode ? { replace: true } : {}),
          });
          setTranscript("");
          setReplaceMode(false);
          if (result.kind === "inquiry") {
            setInquiry(result);
            if (result.draft) {
              setDraft(result.draft);
              setUiState(stateForDraft(result.draft));
            }
            const msg = result.speech?.text || result.message;
            appendFeed("assistant", msg, result.speech?.locale);
            deliverSpeech(msg, result.speech?.locale);
          } else {
            setInquiry(null);
            setDraft(result);
            setUiState(result.status === "cancelled" ? "ready" : stateForDraft(result));
            if (result.speech) {
              appendFeed("assistant", result.speech.text, result.speech.locale);
              deliverSpeech(result.speech.text, result.speech.locale);
            }
          }
        } else {
          const loc = localePref === "auto" ? undefined : localePref;
          const result = await api.createDraft(text, loc);
          setTranscript("");
          setReplaceMode(false);
          if (result.kind === "inquiry") {
            setDraft(null);
            setInquiry(result);
            setUiState("ready");
            const msg = result.speech?.text || result.message;
            appendFeed("assistant", msg, result.speech?.locale);
            deliverSpeech(msg, result.speech?.locale);
          } else {
            setInquiry(null);
            setDraft(result);
            setUiState(stateForDraft(result));
            if (result.speech) {
              appendFeed("assistant", result.speech.text, result.speech.locale);
              deliverSpeech(result.speech.text, result.speech.locale);
            }
          }
        }
      } catch (e) {
        if (e instanceof ApiClientError) {
          setErrorMsg(e.message);
          setErrorCode(e.code);
          if (e.code === "restate_transaction") {
            setReplaceMode(true);
          }
          setUiState("error");
        } else {
          setErrorMsg("Connection error while contacting LedgR server.");
          setErrorCode("network_error");
          setUiState("error");
        }
      }
    },
    [isOnline, hydrated, restoreDraftId, pendingConfirm, draft, replaceMode, localePref, appendFeed, deliverSpeech, runConfirm],
  );

  const handleSelectEntity = useCallback(
    async (selection: { customer_id?: string; product_id?: string; new_customer_name?: string }) => {
      if (!draft || !isOnline) return;
      setUiState("processing");
      setErrorMsg(null);
      setErrorCode(null);
      try {
        const updated = await api.turnDraft(draft.id, draft.revision, selection);
        if (updated.kind === "draft") {
          setDraft(updated);
          if (selection.new_customer_name && updated.customer_id) triggerRefresh();
          setUiState(stateForDraft(updated));
          if (updated.speech) {
            appendFeed("assistant", updated.speech.text, updated.speech.locale);
            deliverSpeech(updated.speech.text, updated.speech.locale);
          }
        }
      } catch (e) {
        if (e instanceof ApiClientError) {
          setErrorMsg(e.message);
          setErrorCode(e.code);
        } else {
          setErrorMsg("Failed to apply selection.");
        }
        setUiState("error");
      }
    },
    [draft, isOnline, appendFeed, deliverSpeech, triggerRefresh],
  );

  const handleCancelDraft = useCallback(async () => {
    if (!draft) return;
    setUiState("processing");
    setErrorMsg(null);
    try {
      const res = await api.cancelDraft(draft.id, draft.revision);
      setDraft(null);
      setPendingConfirm(null);
      setReplaceMode(false);
      setUiState("ready");
      if (res.speech) {
        appendFeed("assistant", res.speech.text, res.speech.locale);
        deliverSpeech(res.speech.text, res.speech.locale);
      } else {
        appendFeed("assistant", "Draft cancelled.");
      }
    } catch (e) {
      if (e instanceof ApiClientError && e.code === "terminal_draft") {
        setDraft(null);
        setUiState("ready");
      } else {
        setErrorMsg(e instanceof Error ? e.message : "Unable to cancel draft.");
        setErrorCode(e instanceof ApiClientError ? e.code : "network_error");
        setUiState("error");
      }
    }
  }, [draft, appendFeed, deliverSpeech]);

  const handleRefreshStaleDraft = useCallback(async () => {
    if (!draft) return;
    setUiState("processing");
    setErrorMsg(null);
    setErrorCode(null);
    try {
      const latest = await api.getDraft(draft.id);
      if (latest.status === "awaiting_confirmation" || latest.status === "clarification_required") {
        setDraft(latest);
        setUiState(latest.status);
        if (latest.speech) deliverSpeech(latest.speech.text, latest.speech.locale);
      } else {
        setDraft(null);
        setUiState("ready");
      }
    } catch (e) {
      setErrorMsg(e instanceof Error ? e.message : "Could not refresh draft.");
      setUiState("error");
    }
  }, [draft, deliverSpeech]);

  const handleToggleTts = () => {
    const next = !ttsEnabled;
    setTtsEnabled(next);
    saveTtsEnabled(next);
    if (!next) {
      stopSpeaking();
      setTtsNotice(null);
    }
  };

  async function handleQuerySelection(id: string) {
    if (!inquiry || !isOnline || pendingConfirm || restoreDraftId) return;
    const product = inquiry.intent === "product_price";
    const question = product ? "What is the product price?"
      : inquiry.intent === "payment_reminder" ? "Payment reminder"
      : inquiry.intent === "customer_history" ? "Show customer transaction history"
      : "How much does the customer owe?";
    setUiState("processing");
    try {
      const result = await api.createDraft(question, inquiry.speech?.locale,
        product ? { query_product_id: id } : { query_customer_id: id });
      if (result.kind === "inquiry") {
        setInquiry(result);
        const message = result.speech?.text || result.message;
        appendFeed("assistant", message, result.speech?.locale);
        deliverSpeech(message, result.speech?.locale);
      }
      setUiState(draft ? stateForDraft(draft) : "ready");
    } catch (error) {
      setErrorMsg(error instanceof Error ? error.message : "Could not load the selected result.");
      setErrorCode(null);
      setUiState("error");
    }
  }

  if (!open) return null;

  const effectiveState: VoiceInteractionState = !isOnline ? "offline" : uiState;
  const badge = STATE_BADGE[effectiveState];
  const isBusy = uiState === "processing" || uiState === "saving";
  const draftLocked = !hydrated || Boolean(restoreDraftId || pendingConfirm);
  const activeDraft =
    draft && (draft.status === "awaiting_confirmation" || draft.status === "clarification_required")
      ? draft
      : null;

  const panelW = Math.min(viewport.w - 24, 410);
  const maxPanelH = Math.min(viewport.h - 24, 620);
  const renderedH = panelRef.current?.offsetHeight || Math.min(maxPanelH, 460);
  const clampedPanel = clampPosition(panelPos, panelW, renderedH);

  return (
    <div
      ref={panelRef}
      role="dialog"
      aria-label="LedgR Floating Voice Copilot"
      style={
        expanded
          ? undefined
          : { left: clampedPanel.x, top: clampedPanel.y, width: panelW, maxHeight: maxPanelH }
      }
      className={
        expanded
          ? "fixed z-50 inset-3 sm:inset-6 lg:left-72 flex flex-col rounded-2xl bg-white/95 backdrop-blur-md shadow-2xl border border-navy-200/80 overflow-hidden"
          : "fixed z-50 flex flex-col rounded-2xl bg-white/92 backdrop-blur-md shadow-2xl border border-navy-200/80 overflow-hidden"
      }
    >
      {/* Draggable Semi-Transparent Header */}
      <div
        onPointerDown={(e) => {
          if (expanded || (e.target as HTMLElement).closest("button")) return;
          (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
          dragRef.current = {
            pointerId: e.pointerId,
            startClientX: e.clientX,
            startClientY: e.clientY,
            startX: clampedPanel.x,
            startY: clampedPanel.y,
          };
        }}
        onPointerMove={(e) => {
          const d = dragRef.current;
          if (!d || d.pointerId !== e.pointerId) return;
          const next = clampPosition(
            { x: d.startX + (e.clientX - d.startClientX), y: d.startY + (e.clientY - d.startClientY) },
            panelW,
            renderedH,
          );
          setPanelPos(next);
        }}
        onPointerUp={(e) => {
          const d = dragRef.current;
          dragRef.current = null;
          if (d) saveWidgetPosition(clampPosition(panelPos, panelW, renderedH));
        }}
        className={`shrink-0 bg-navy-900/95 text-white select-none ${
          expanded ? "" : "touch-none cursor-grab active:cursor-grabbing"
        }`}
      >
        <div className="flex items-center justify-between gap-2 px-3.5 pt-2.5 pb-1.5">
          <div className="flex items-center gap-2 min-w-0">
            {!expanded && <GripHorizontal className="w-4 h-4 text-navy-300 shrink-0" />}
            <div className="w-7 h-7 rounded-full bg-emerald-500/20 flex items-center justify-center shrink-0">
              <Mic className="w-4 h-4 text-emerald-400" />
            </div>
            <span className="text-sm font-bold tracking-tight whitespace-nowrap">Voice Copilot</span>
          </div>

          <div className="flex items-center gap-0.5 shrink-0">
          <button
            type="button"
            onClick={handleToggleTts}
            className="min-w-[40px] min-h-[40px] rounded-lg hover:bg-white/10 flex items-center justify-center text-navy-200 hover:text-white"
            aria-label={ttsEnabled ? "Mute voice responses" : "Enable voice responses"}
            title={ttsEnabled ? "Voice output on" : "Voice output muted"}
          >
            {ttsEnabled ? <Volume2 className="w-4 h-4 text-emerald-400" /> : <VolumeX className="w-4 h-4" />}
          </button>

          {!expanded && (
            <button
              type="button"
              onClick={() => {
                saveWidgetPosition(null);
                setPanelPos(defaultPanelPosition());
              }}
              className="min-w-[40px] min-h-[40px] rounded-lg hover:bg-white/10 flex items-center justify-center text-navy-200 hover:text-white"
              aria-label="Reset widget position"
              title="Reset position"
            >
              <RotateCcw className="w-4 h-4" />
            </button>
          )}

          <button
            type="button"
            onClick={() => setExpanded((v) => !v)}
            className="min-w-[40px] min-h-[40px] rounded-lg hover:bg-white/10 flex items-center justify-center text-navy-200 hover:text-white"
            aria-label={expanded ? "Compact view" : "Expand view"}
            title={expanded ? "Compact view" : "Expand view"}
          >
            {expanded ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
          </button>

          <button
            type="button"
            onClick={onClose}
            className="min-w-[40px] min-h-[40px] rounded-lg hover:bg-white/10 flex items-center justify-center text-navy-200 hover:text-white"
            aria-label="Collapse voice widget"
            title="Collapse"
          >
            <ChevronDown className="w-5 h-5" />
          </button>
          </div>
        </div>
        <div className="px-3.5 pb-2 flex items-center justify-between gap-2">
          <span className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full whitespace-nowrap ${badge.cls}`}>
            {badge.label}
          </span>
          {activeDraft && (
            <span className="text-[11px] text-navy-200 font-medium">
              Draft Rev #{activeDraft.revision}
            </span>
          )}
        </div>
      </div>

      {/* Scrollable Body */}
      <div className="flex-1 min-h-0 overflow-y-auto px-3.5 py-3 space-y-3">
        {/* Offline Banner */}
        {!isOnline && (
          <div className="rounded-xl bg-amber-50 border border-amber-300 p-3 flex items-start gap-2.5 text-xs text-amber-950">
            <WifiOff className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold">You are offline</p>
              <p className="mt-0.5">Unfinished drafts and typed transcripts are preserved locally and will resume when online.</p>
            </div>
          </div>
        )}

        {/* Official Wispr Flow Dictation Guidance */}
        <div className="rounded-xl bg-navy-50/80 border border-navy-200/70 p-2.5 text-xs">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-1.5 font-semibold text-navy-800">
              <Keyboard className="w-3.5 h-3.5 text-emerald-600" />
              <span>Wispr Flow ({wispr.platformLabel}): {wispr.pushToTalk}</span>
            </div>
            <button
              type="button"
              onClick={() => setShowWisprHelp((v) => !v)}
              className="text-[11px] font-medium text-emerald-700 hover:underline px-1"
            >
              {showWisprHelp ? "Hide guide" : "How to dictate"}
            </button>
          </div>
          {showWisprHelp && (
            <div className="mt-1.5 text-[11px] text-navy-600 space-y-1">
              <p>{wispr.instruction}</p>
              <p className="text-navy-500">
                Hands-free: <span className="font-mono font-semibold text-navy-700">{wispr.handsFree}</span>
              </p>
            </div>
          )}
        </div>

        {/* TTS Availability Notice (only when platform lacks voice) */}
        {ttsNotice && (
          <div className="rounded-lg bg-navy-50 border border-navy-200 px-3 py-1.5 text-[11px] text-navy-600">
            {ttsNotice}
          </div>
        )}

        {/* Recent Transcript / Response Feed */}
        {feed.length > 0 && (
          <div className="space-y-2 max-h-36 overflow-y-auto pr-1">
            {feed.slice(-4).map((item) => (
              <div
                key={item.id}
                className={`flex ${item.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`max-w-[88%] rounded-xl px-3 py-2 text-xs leading-relaxed ${
                    item.role === "user"
                      ? "bg-navy-800 text-white"
                      : "bg-navy-100/80 text-navy-900 flex items-start gap-2"
                  }`}
                >
                  <span>{item.text}</span>
                  {item.role === "assistant" && (
                    <button
                      type="button"
                      onClick={() => deliverSpeech(item.text, item.locale)}
                      className="text-navy-500 hover:text-emerald-600 shrink-0 mt-0.5"
                      aria-label="Speak response"
                    >
                      <Volume2 className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Processing / Saving State */}
        {isBusy && (
          <div className="rounded-xl bg-blue-50 border border-blue-200 p-4 flex items-center justify-center gap-2.5 text-sm font-medium text-blue-900">
            <Loader2 className="w-5 h-5 animate-spin text-emerald-600" />
            <span>{uiState === "saving" ? "Committing ledger entry…" : "Interpreting transcript…"}</span>
          </div>
        )}

        {/* Interrupted Confirmation Recovery Banner */}
        {pendingConfirm && uiState !== "saving" && uiState !== "error" && (
          <div className="rounded-xl bg-amber-50 border border-amber-300 p-3 space-y-2 text-xs">
            <div className="flex items-start gap-2 text-amber-950 font-medium">
              <AlertTriangle className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
              <span>An interrupted save request was recovered for this workspace.</span>
            </div>
            <div className="flex gap-2">
              <button
                type="button"
                disabled={!isOnline || Boolean(restoreDraftId) || isBusy}
                onClick={() => runConfirm(pendingConfirm)}
                className="min-h-[40px] px-3 py-1.5 rounded-lg bg-emerald-600 text-white font-semibold disabled:opacity-50"
              >
                Replay Confirmation
              </button>
            </div>
          </div>
        )}

        {/* Error Recovery */}
        {uiState === "error" && errorMsg && (
          <div className="rounded-xl bg-red-50 border border-red-200 p-3.5 space-y-2.5">
            <div className="flex items-start gap-2 text-xs font-medium text-red-900">
              <AlertCircle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
              <span>{errorMsg}</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {pendingConfirm && (
                <button
                  type="button"
                  disabled={!isOnline || Boolean(restoreDraftId)}
                  onClick={() => runConfirm(pendingConfirm)}
                  className="min-h-[42px] px-3.5 py-2 rounded-lg bg-emerald-600 text-white text-xs font-semibold hover:bg-emerald-700"
                >
                  Retry Confirmation
                </button>
              )}
              {restoreDraftId && errorCode === "draft_restore_failed" && (
                <button type="button" disabled={!isOnline} onClick={() => setRestoreAttempt((n) => n + 1)}
                  className="min-h-[42px] px-3.5 py-2 rounded-lg bg-white border border-red-300 text-red-900 text-xs font-semibold">
                  Retry Draft Restore
                </button>
              )}
              {(errorCode === "stale_draft" || errorCode === "terminal_draft") && draft && (
                <button
                  type="button"
                  onClick={handleRefreshStaleDraft}
                  className="min-h-[42px] px-3.5 py-2 rounded-lg bg-white border border-red-300 text-red-900 text-xs font-semibold flex items-center gap-1.5"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  Refresh Latest Draft
                </button>
              )}
              {!restoreDraftId && <button
                type="button"
                onClick={() => {
                  setErrorMsg(null);
                  setErrorCode(null);
                  setUiState(activeDraft ? stateForDraft(activeDraft) : "awaiting_dictation");
                  inputRef.current?.focus();
                }}
                className="min-h-[42px] px-3.5 py-2 rounded-lg bg-white border border-red-200 text-red-800 text-xs font-semibold"
              >
                Dismiss
              </button>}
            </div>
          </div>
        )}

        {/* Committed Receipt Success View */}
        {uiState === "saved" && receipt && (
          <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-4 space-y-2.5">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-sm font-bold text-emerald-800">
                <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                Transaction Saved
              </span>
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-white text-navy-700 border border-emerald-200">
                {kindLabel(receipt.kind)}
              </span>
            </div>
            <div className="text-2xl font-bold text-navy-900">
              {formatPaiseShort(receipt.total_paise)}
            </div>
            {receipt.product && (
              <div className="text-xs font-medium text-navy-700">
                {receipt.product.display_name} • {formatQuantity(receipt.product.quantity, receipt.product.unit)}
              </div>
            )}
            <div className="flex flex-wrap gap-2 text-xs">
              {receipt.payments.map((p, idx) => (
                <span
                  key={idx}
                  className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg font-medium border ${
                    p.verification_status === "pending_verification"
                      ? "bg-amber-50 border-amber-200 text-amber-800"
                      : "bg-white border-emerald-200 text-navy-800"
                  }`}
                >
                  {p.verification_status === "pending_verification" && <AlertTriangle className="w-3 h-3" />}
                  {kindLabel(p.method)}: {formatPaiseShort(p.amount_paise)}
                  {p.verification_status === "pending_verification" && " (Pending verification)"}
                </span>
              ))}
              {receipt.credit_paise > 0 && (
                <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg font-medium bg-amber-50 border border-amber-200 text-amber-800">
                  Credit: {formatPaiseShort(receipt.credit_paise)}
                </span>
              )}
            </div>
            <p className="text-[11px] text-navy-500 font-mono">ID: {receipt.transaction_id}</p>
            <div className="flex gap-2 pt-1">
              <button
                type="button"
                onClick={() => {
                  if (autoCollapseTimer.current) clearTimeout(autoCollapseTimer.current);
                  setReceipt(null);
                  setUiState("awaiting_dictation");
                  inputRef.current?.focus();
                }}
                className="flex-1 min-h-[40px] rounded-lg bg-white border border-emerald-300 text-emerald-800 text-xs font-semibold"
              >
                New Transaction
              </button>
              <button
                type="button"
                onClick={onClose}
                className="min-h-[40px] px-4 rounded-lg bg-emerald-600 text-white text-xs font-semibold"
              >
                Done
              </button>
            </div>
          </div>
        )}

        {/* Active Draft Preview & Confirmation */}
        {activeDraft && !isBusy && (
          <DraftPreviewCard
            labels={labels}
            draft={activeDraft}
            loading={isBusy}
            offline={!isOnline || draftLocked}
            onSelectCustomer={(id) => handleSelectEntity({ customer_id: id })}
            onAddCustomer={(name) => handleSelectEntity({ new_customer_name: name })}
            onSelectProduct={(id) => handleSelectEntity({ product_id: id })}
            onQuickTurn={(text) => handleTranscriptSubmit(text)}
            onEnableReplace={() => {
              setReplaceMode(true);
              inputRef.current?.focus();
            }}
            onConfirm={() =>
              runConfirm({
                draftId: activeDraft.id,
                revision: activeDraft.revision,
                approval: { source: "button" },
                idempotencyKey: idempotencyKey(),
              })
            }
            onCancel={handleCancelDraft}
          />
        )}

        {/* Read-only Inquiry Card */}
        {inquiry && !isBusy && (
          <InquiryCard
            inquiry={inquiry}
            onSelectQueryCandidate={handleQuerySelection}
            onReplaySpeech={(text, loc) => deliverSpeech(text, loc)}
          />
        )}

        {/* Sample Transcripts Drawer */}
        <div>
          <button
            type="button"
            onClick={() => setShowSamples((v) => !v)}
            className="inline-flex items-center gap-1.5 text-xs font-medium text-navy-600 hover:text-emerald-700 py-1"
          >
            <Sparkles className="w-3.5 h-3.5 text-emerald-600" />
            <span>{showSamples ? "Hide sample transcripts" : "Sample multilingual transcripts"}</span>
          </button>
          {showSamples && (
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              {SAMPLE_TRANSCRIPTS.map((s) => (
                <button
                  key={s.label}
                  type="button"
                  disabled={draftLocked}
                  onClick={() => {
                    setTranscript(s.text);
                    inputRef.current?.focus();
                    setUiState("awaiting_dictation");
                  }}
                  className="text-left text-[11px] bg-navy-50 hover:bg-emerald-50 border border-navy-200 hover:border-emerald-300 rounded-lg px-2.5 py-1.5 text-navy-800"
                >
                  <span className="font-semibold block">{s.label}</span>
                  <span className="text-navy-500 line-clamp-1">{s.text}</span>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Focused Dictation & Manual Input Footer */}
      <div className="shrink-0 border-t border-navy-200/70 bg-white/95 px-3.5 py-2.5 space-y-2">
        {/* Controls row: Focus & Dictate + Locale + Replace toggle */}
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <button
            type="button"
            onClick={focusDictationInput}
            disabled={draftLocked}
            className="min-h-[36px] px-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold flex items-center gap-1.5 hover:bg-emerald-100"
          >
            <Mic className="w-3.5 h-3.5" />
            {labels.dictate}
          </button>

          <div className="flex items-center gap-2">
            {activeDraft && (
              <label className="flex items-center gap-1.5 text-[11px] font-medium text-navy-700 cursor-pointer">
                <input
                  type="checkbox"
                  checked={replaceMode}
                  onChange={(e) => setReplaceMode(e.target.checked)}
                  className="rounded border-navy-300 text-emerald-600 focus:ring-emerald-500"
                />
                {labels.restate}
              </label>
            )}

            <select
              value={localePref}
              onChange={(e) => setLocalePref(e.target.value as typeof localePref)}
              aria-label="Preferred speech language"
              className="text-xs border border-navy-200 rounded-lg px-2 py-1 bg-white text-navy-800 min-h-[34px]"
            >
              <option value="auto">Auto (EN/TE/HI)</option>
              <option value="en-IN">English (IN)</option>
              <option value="te-IN">తెలుగు (TE)</option>
              <option value="hi-IN">हिन्दी (HI)</option>
            </select>
          </div>
        </div>

        {/* Focused Textarea + Submit */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleTranscriptSubmit(transcript);
          }}
          className="flex gap-2 items-end"
        >
          <textarea
            data-voice-transcript
            ref={inputRef}
            rows={2}
            value={transcript}
            onFocus={() => {
              if (!activeDraft && !isBusy && isOnline && uiState !== "saved") {
                setUiState("awaiting_dictation");
              }
            }}
            onChange={(e) => setTranscript(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                e.preventDefault();
                if (transcript.trim() && !isBusy) {
                  handleTranscriptSubmit(transcript);
                }
              }
            }}
            placeholder={
              activeDraft
                ? replaceMode
                  ? "Restate complete transaction…"
                  : "Dictate correction, question, or 'Confirm' / 'Save చెయ్యి'…"
                : "Dictate with Wispr Flow or type a sale, repayment, or question…"
            }
            disabled={isBusy || draftLocked}
            className="flex-1 min-h-[52px] max-h-28 resize-none rounded-xl border border-navy-300 bg-white px-3.5 py-2.5 text-sm text-navy-900 placeholder:text-navy-400 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500 disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={isBusy || draftLocked || !transcript.trim() || !isOnline}
            className="min-h-[52px] min-w-[52px] rounded-xl bg-emerald-600 text-white flex items-center justify-center hover:bg-emerald-700 active:scale-95 transition disabled:opacity-45"
            aria-label={labels.send}
          >
            {isBusy ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
          </button>
        </form>
      </div>
    </div>
  );
}
