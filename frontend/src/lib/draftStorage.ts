const DB_NAME = "ledgr_voice_recovery";
const DB_VERSION = 1;
const STORE_NAME = "workspace_drafts";
const POS_KEY = "ledgr_voice_widget_pos_v1";
const TTS_KEY = "ledgr_voice_tts_enabled_v1";

export interface VoiceFeedEntry {
  id: string;
  role: "user" | "assistant";
  text: string;
  locale?: string;
  timestamp: number;
}

export interface PendingConfirmation {
  draftId: string;
  revision: number;
  approval: { source: "button" | "transcript"; text?: string };
  idempotencyKey: string;
}

export interface PersistedVoiceState {
  businessId: string;
  draftId: string | null;
  transcriptText: string;
  replaceMode: boolean;
  localePref: "auto" | "en-IN" | "hi-IN" | "te-IN";
  feed: VoiceFeedEntry[];
  pendingConfirmation: PendingConfirmation | null;
  updatedAt: number;
}

export interface WidgetPosition {
  x: number;
  y: number;
}

function openDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    if (typeof indexedDB === "undefined") {
      reject(new Error("IndexedDB unavailable"));
      return;
    }
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        db.createObjectStore(STORE_NAME, { keyPath: "businessId" });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error || new Error("IndexedDB error"));
  });
}

function fallbackKey(businessId: string): string {
  return `ledgr_voice_state_${businessId}`;
}

export async function loadVoiceState(businessId: string): Promise<PersistedVoiceState | null> {
  try {
    const db = await openDb();
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, "readonly");
      const store = tx.objectStore(STORE_NAME);
      const req = store.get(businessId);
      req.onsuccess = () => resolve((req.result as PersistedVoiceState | undefined) ?? null);
      req.onerror = () => reject(req.error);
    });
  } catch {
    try {
      const raw = localStorage.getItem(fallbackKey(businessId));
      return raw ? (JSON.parse(raw) as PersistedVoiceState) : null;
    } catch {
      return null;
    }
  }
}

export async function saveVoiceState(state: PersistedVoiceState): Promise<void> {
  try {
    const db = await openDb();
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, "readwrite");
      tx.objectStore(STORE_NAME).put(state);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } catch {
    try {
      localStorage.setItem(fallbackKey(state.businessId), JSON.stringify(state));
    } catch {
      // ignore storage quota errors
    }
  }
}

export async function clearVoiceState(businessId: string): Promise<void> {
  try {
    const db = await openDb();
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, "readwrite");
      tx.objectStore(STORE_NAME).delete(businessId);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } catch {
    try {
      localStorage.removeItem(fallbackKey(businessId));
    } catch {
      // ignore
    }
  }
}

export function loadWidgetPosition(): WidgetPosition | null {
  try {
    const raw = localStorage.getItem(POS_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as Partial<WidgetPosition>;
    if (typeof parsed.x === "number" && typeof parsed.y === "number") {
      return { x: parsed.x, y: parsed.y };
    }
    return null;
  } catch {
    return null;
  }
}

export function saveWidgetPosition(pos: WidgetPosition | null): void {
  try {
    if (pos === null) {
      localStorage.removeItem(POS_KEY);
    } else {
      localStorage.setItem(POS_KEY, JSON.stringify(pos));
    }
  } catch {
    // ignore
  }
}

export function loadTtsEnabled(): boolean {
  try {
    const raw = localStorage.getItem(TTS_KEY);
    return raw === null ? true : raw === "true";
  } catch {
    return true;
  }
}

export function saveTtsEnabled(enabled: boolean): void {
  try {
    localStorage.setItem(TTS_KEY, String(enabled));
  } catch {
    // ignore
  }
}
