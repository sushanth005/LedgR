import { useState, useRef, useEffect, useCallback } from "react";
import { Mic, Send, X, Check, AlertCircle, Loader2, ChevronDown } from "lucide-react";
import { api } from "@/api";
import { idempotencyKey, formatPaiseShort, kindLabel, kindColor } from "@/lib/utils";
import type { Draft, Receipt } from "@/types";

// ---------------------------------------------------------------------------
// State machine
// ---------------------------------------------------------------------------
type CopilotPhase =
  | "idle"
  | "composing"
  | "previewing"
  | "confirming"
  | "success"
  | "error";

// ---------------------------------------------------------------------------
// Draft preview sub-component
// ---------------------------------------------------------------------------
function DraftPreview({
  draft,
  loading,
  onCorrect,
  onConfirm,
  onCancel,
  onSelectCustomer,
}: {
  draft: Draft;
  loading: boolean;
  onCorrect: (text: string) => void;
  onConfirm: () => void;
  onCancel: () => void;
  onSelectCustomer: (id: string) => void;
}) {
  const [correction, setCorrection] = useState("");

  return (
    <div className="space-y-3">
      {/* Intent badge + customer */}
      <div className="flex items-center gap-2 flex-wrap">
        <span
          className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${kindColor(draft.intent)}`}
        >
          {kindLabel(draft.intent)}
        </span>
        {draft.customer_name && (
          <span className="text-sm font-medium text-[#243b53]">
            {draft.customer_name}
          </span>
        )}
      </div>

      {/* Total amount */}
      <p className="text-2xl font-bold text-[#102a43]">
        {formatPaiseShort(draft.total_paise)}
      </p>

      {/* Payment breakdown */}
      <div className="grid grid-cols-3 gap-2 text-sm">
        {draft.cash_paise > 0 && (
          <div className="rounded-lg bg-green-50 p-2 text-center">
            <div className="text-xs text-green-600">Cash</div>
            <div className="font-semibold text-green-800">
              {formatPaiseShort(draft.cash_paise)}
            </div>
          </div>
        )}
        {draft.upi_paise > 0 && (
          <div className="rounded-lg bg-indigo-50 p-2 text-center">
            <div className="text-xs text-indigo-600">UPI</div>
            <div className="font-semibold text-indigo-800">
              {formatPaiseShort(draft.upi_paise)}
            </div>
          </div>
        )}
        {draft.credit_paise > 0 && (
          <div className="rounded-lg bg-amber-50 p-2 text-center">
            <div className="text-xs text-amber-600">Credit</div>
            <div className="font-semibold text-amber-800">
              {formatPaiseShort(draft.credit_paise)}
            </div>
          </div>
        )}
      </div>

      {/* Clarification required */}
      {draft.status === "clarification_required" && (
        <div className="space-y-2">
          {draft.clarification && (
            <p className="text-sm text-amber-700 bg-amber-50 rounded-lg p-2">
              {draft.clarification}
            </p>
          )}
          {draft.candidate_customers.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {draft.candidate_customers.map((c) => (
                <button
                  key={c.id}
                  type="button"
                  onClick={() => onSelectCustomer(c.id)}
                  disabled={loading}
                  className="min-h-[48px] rounded-lg border border-[#243b53]/20 px-4 py-2 text-sm font-medium text-[#102a43] hover:bg-[#102a43]/5 active:bg-[#102a43]/10 transition-colors disabled:opacity-50"
                >
                  {c.display_name}
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Awaiting confirmation */}
      {draft.status === "awaiting_confirmation" && (
        <div className="flex gap-3 pt-1">
          <button
            type="button"
            onClick={onConfirm}
            disabled={loading}
            className="flex-1 min-h-[48px] rounded-xl bg-[#10b981] text-white font-semibold text-base hover:bg-[#059669] active:bg-[#047857] transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
          >
            {loading ? (
              <Loader2 size={20} className="animate-spin" />
            ) : (
              <Check size={20} />
            )}
            Confirm
          </button>
          <button
            type="button"
            onClick={onCancel}
            disabled={loading}
            className="min-h-[48px] rounded-xl border-2 border-[#243b53]/20 px-5 font-semibold text-[#243b53] hover:bg-[#243b53]/5 active:bg-[#243b53]/10 transition-colors disabled:opacity-50"
          >
            Cancel
          </button>
        </div>
      )}

      {/* Correction input */}
      <form
        className="flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          const text = correction.trim();
          if (text) {
            onCorrect(text);
            setCorrection("");
          }
        }}
      >
        <input
          type="text"
          value={correction}
          onChange={(e) => setCorrection(e.target.value)}
          placeholder="Correct something…"
          disabled={loading}
          className="flex-1 min-h-[48px] rounded-xl border border-[#243b53]/20 px-4 text-sm text-[#102a43] placeholder:text-[#243b53]/40 focus:outline-none focus:ring-2 focus:ring-[#10b981]/40 disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={loading || !correction.trim()}
          className="min-h-[48px] min-w-[48px] rounded-xl bg-[#10b981] text-white flex items-center justify-center hover:bg-[#059669] active:bg-[#047857] transition-colors disabled:opacity-50"
        >
          <Send size={18} />
        </button>
      </form>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Voice copilot panel
// ---------------------------------------------------------------------------
interface VoiceCopilotProps {
  open: boolean;
  onClose: () => void;
}

export default function VoiceCopilot({ open, onClose }: VoiceCopilotProps) {
  const [phase, setPhase] = useState<CopilotPhase>("idle");
  const [transcript, setTranscript] = useState("");
  const [draft, setDraft] = useState<Draft | null>(null);
  const [receipt, setReceipt] = useState<Receipt | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [inquiryMsg, setInquiryMsg] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const successTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Auto-focus input when panel opens
  useEffect(() => {
    if (open && inputRef.current) {
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [open]);

  // Reset state when panel closes
  useEffect(() => {
    if (!open) {
      // Small delay so slide-down animation isn't jarring
      const t = setTimeout(() => {
        setPhase("idle");
        setTranscript("");
        setDraft(null);
        setReceipt(null);
        setLoading(false);
        setError(null);
        setInquiryMsg(null);
      }, 300);
      return () => clearTimeout(t);
    }
  }, [open]);

  // Cleanup success timer
  useEffect(() => {
    return () => {
      if (successTimer.current) clearTimeout(successTimer.current);
    };
  }, []);

  // ---- handlers ----

  const handleSubmit = useCallback(
    async (text: string) => {
      if (!text.trim()) return;
      setLoading(true);
      setError(null);
      setInquiryMsg(null);
      setPhase("composing");
      try {
        const result = await api.createDraft(text);
        if (result.kind === "inquiry") {
          // Inquiry – show message, optionally set draft if present
          setInquiryMsg(result.message);
          if (result.draft) {
            setDraft(result.draft);
            setPhase("previewing");
          } else {
            setPhase("idle");
          }
        } else {
          setDraft(result);
          setPhase("previewing");
        }
      } catch (e: any) {
        setError(e?.message || "Something went wrong");
        setPhase("error");
      } finally {
        setLoading(false);
      }
    },
    [],
  );

  const handleCorrect = useCallback(
    async (text: string) => {
      if (!draft) return;
      setLoading(true);
      setError(null);
      try {
        const result = await api.turnDraft(draft.id, draft.revision, {
          transcript: text,
        });
        if ("kind" in result && result.kind === "inquiry") {
          setInquiryMsg(result.message);
          if (result.draft) {
            setDraft(result.draft);
          }
        } else if (result.kind === "draft") {
          setDraft(result as Draft);
        }
      } catch (e: any) {
        setError(e?.message || "Correction failed");
      } finally {
        setLoading(false);
      }
    },
    [draft],
  );

  const handleSelectCustomer = useCallback(
    async (customerId: string) => {
      if (!draft) return;
      setLoading(true);
      setError(null);
      try {
        const result = await api.turnDraft(draft.id, draft.revision, {
          customer_id: customerId,
        });
        if ("kind" in result && result.kind === "inquiry") {
          setInquiryMsg(result.message);
          if (result.draft) setDraft(result.draft);
        } else if (result.kind === "draft") {
          setDraft(result as Draft);
        }
      } catch (e: any) {
        setError(e?.message || "Selection failed");
      } finally {
        setLoading(false);
      }
    },
    [draft],
  );

  const handleConfirm = useCallback(async () => {
    if (!draft) return;
    setLoading(true);
    setError(null);
    setPhase("confirming");
    try {
      const r = await api.confirmDraft(
        draft.id,
        draft.revision,
        { source: "button" },
        idempotencyKey(),
      );
      setReceipt(r);
      setPhase("success");
      successTimer.current = setTimeout(() => onClose(), 2000);
    } catch (e: any) {
      setError(e?.message || "Confirmation failed");
      setPhase("error");
    } finally {
      setLoading(false);
    }
  }, [draft, onClose]);

  const handleCancel = useCallback(async () => {
    if (!draft) return;
    setLoading(true);
    try {
      await api.cancelDraft(draft.id, draft.revision);
    } catch {
      // best-effort
    }
    setDraft(null);
    setPhase("idle");
    setTranscript("");
    setLoading(false);
  }, [draft]);

  const handleRetry = useCallback(() => {
    setError(null);
    if (draft) {
      setPhase("previewing");
    } else {
      setPhase("idle");
    }
  }, [draft]);

  // ---- FAB (always rendered) ----
  if (!open) return null;

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 z-40 bg-black/30 backdrop-blur-sm lg:bg-transparent lg:backdrop-blur-none"
        onClick={onClose}
        aria-hidden
      />

      {/* Panel */}
      <div className="fixed z-50 inset-x-0 bottom-0 lg:inset-auto lg:right-6 lg:bottom-6 lg:w-[400px] animate-slide-up">
        <div className="bg-white rounded-t-2xl lg:rounded-2xl shadow-2xl border border-[#243b53]/10 max-h-[85vh] flex flex-col">
          {/* Header */}
          <div className="flex items-center justify-between px-4 py-3 border-b border-[#243b53]/10">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-full bg-[#10b981]/10 flex items-center justify-center">
                <Mic size={16} className="text-[#10b981]" />
              </div>
              <h2 className="font-semibold text-[#102a43] text-sm">
                Voice Copilot
              </h2>
            </div>
            <button
              type="button"
              onClick={onClose}
              className="min-w-[48px] min-h-[48px] flex items-center justify-center rounded-xl hover:bg-[#243b53]/5 transition-colors"
              aria-label="Close"
            >
              <ChevronDown size={20} className="text-[#243b53]" />
            </button>
          </div>

          {/* Body */}
          <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
            {/* Inquiry message */}
            {inquiryMsg && (
              <div className="bg-blue-50 text-blue-800 text-sm rounded-lg p-3">
                {inquiryMsg}
              </div>
            )}

            {/* Error state */}
            {phase === "error" && error && (
              <div className="space-y-3">
                <div className="bg-red-50 text-red-700 rounded-lg p-3 text-sm flex items-start gap-2">
                  <AlertCircle size={16} className="mt-0.5 shrink-0" />
                  <span>{error}</span>
                </div>
                <button
                  type="button"
                  onClick={handleRetry}
                  className="min-h-[48px] w-full rounded-xl border-2 border-red-200 text-red-700 font-medium hover:bg-red-50 transition-colors"
                >
                  Retry
                </button>
              </div>
            )}

            {/* Success state */}
            {phase === "success" && receipt && (
              <div className="text-center space-y-2 py-4">
                <div className="w-16 h-16 rounded-full bg-[#10b981]/10 flex items-center justify-center mx-auto">
                  <Check size={32} className="text-[#10b981]" />
                </div>
                <p className="font-semibold text-[#102a43]">
                  Transaction Recorded
                </p>
                <p className="text-2xl font-bold text-[#102a43]">
                  {formatPaiseShort(receipt.total_paise)}
                </p>
                <p className="text-xs text-[#243b53]/60">
                  {receipt.transaction_id}
                </p>
              </div>
            )}

            {/* Composing loading */}
            {phase === "composing" && loading && (
              <div className="flex items-center justify-center py-8">
                <Loader2 size={28} className="animate-spin text-[#10b981]" />
              </div>
            )}

            {/* Confirming loading */}
            {phase === "confirming" && loading && (
              <div className="flex flex-col items-center justify-center py-8 gap-2">
                <Loader2 size={28} className="animate-spin text-[#10b981]" />
                <p className="text-sm text-[#243b53]/60">Confirming…</p>
              </div>
            )}

            {/* Draft preview */}
            {phase === "previewing" && draft && (
              <DraftPreview
                draft={draft}
                loading={loading}
                onCorrect={handleCorrect}
                onConfirm={handleConfirm}
                onCancel={handleCancel}
                onSelectCustomer={handleSelectCustomer}
              />
            )}

            {/* Inline error (non-phase-breaking) */}
            {phase !== "error" && error && (
              <div className="bg-red-50 text-red-700 rounded-lg p-3 text-sm flex items-start gap-2">
                <AlertCircle size={16} className="mt-0.5 shrink-0" />
                <span>{error}</span>
              </div>
            )}
          </div>

          {/* Input bar (visible in idle/previewing) */}
          {(phase === "idle" || phase === "previewing") && !loading && (
            <div className="border-t border-[#243b53]/10 px-4 py-3 space-y-2">
              <form
                className="flex gap-2"
                onSubmit={(e) => {
                  e.preventDefault();
                  const text = transcript.trim();
                  if (text) {
                    handleSubmit(text);
                    setTranscript("");
                  }
                }}
              >
                <input
                  ref={inputRef}
                  type="text"
                  value={transcript}
                  onChange={(e) => setTranscript(e.target.value)}
                  placeholder="Type or dictate your transaction…"
                  className="flex-1 min-h-[48px] rounded-xl border border-[#243b53]/20 px-4 text-sm text-[#102a43] placeholder:text-[#243b53]/40 focus:outline-none focus:ring-2 focus:ring-[#10b981]/40"
                />
                <button
                  type="submit"
                  disabled={!transcript.trim()}
                  className="min-h-[48px] min-w-[48px] rounded-xl bg-[#10b981] text-white flex items-center justify-center hover:bg-[#059669] active:bg-[#047857] transition-colors disabled:opacity-50"
                  aria-label="Send"
                >
                  <Send size={18} />
                </button>
              </form>
              <p className="text-[11px] text-[#243b53]/40 text-center">
                Activate Wispr Flow or type manually
              </p>
            </div>
          )}
        </div>
      </div>
    </>
  );
}

// ---------------------------------------------------------------------------
// Floating Action Button – rendered separately in AppLayout
// ---------------------------------------------------------------------------
export function VoiceFab({ onClick }: { onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label="Open Voice Copilot"
      className="fixed z-30 right-5 bottom-24 lg:bottom-6 w-14 h-14 rounded-full bg-[#10b981] text-white shadow-lg shadow-[#10b981]/30 flex items-center justify-center hover:bg-[#059669] active:bg-[#047857] transition-colors"
    >
      <Mic size={24} />
    </button>
  );
}
