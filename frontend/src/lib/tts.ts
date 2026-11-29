export interface TtsResult {
  status: "spoken" | "muted" | "unsupported" | "unavailable_voice";
  note?: string;
}

export function isTtsSupported(): boolean {
  return (
    typeof window !== "undefined" &&
    "speechSynthesis" in window &&
    typeof SpeechSynthesisUtterance !== "undefined"
  );
}

export function findVoiceForLocale(locale: string): { voice: SpeechSynthesisVoice | null; voicesLoaded: boolean } {
  if (!isTtsSupported()) return { voice: null, voicesLoaded: false };
  const voices = window.speechSynthesis.getVoices();
  if (voices.length === 0) return { voice: null, voicesLoaded: false };

  const target = locale.toLowerCase();
  const base = target.split("-")[0];

  const exact = voices.find((v) => v.lang.toLowerCase() === target);
  if (exact) return { voice: exact, voicesLoaded: true };

  const prefix = voices.find((v) => v.lang.toLowerCase().split("-")[0] === base);
  if (prefix) return { voice: prefix, voicesLoaded: true };

  return { voice: null, voicesLoaded: true };
}

export function stopSpeaking(): void {
  if (isTtsSupported()) {
    try {
      window.speechSynthesis.cancel();
    } catch {
      // ignore
    }
  }
}

export function speakUtterance(
  text: string,
  locale: string,
  enabled: boolean,
  onUnavailable?: (note: string) => void,
): TtsResult {
  if (!enabled) return { status: "muted" };
  if (!text.trim()) return { status: "muted" };
  if (!isTtsSupported()) {
    return {
      status: "unsupported",
      note: "Text-to-speech is not supported in this browser; shown visually.",
    };
  }

  const { voice } = findVoiceForLocale(locale);
  if (!voice) {
    return {
      status: "unavailable_voice",
      note: `No ${locale} speech voice available on this device; shown visually.`,
    };
  }

  try {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = locale;
    utterance.voice = voice;
    utterance.rate = 0.98;
    utterance.onerror = (event) => {
      if (event.error !== "canceled" && event.error !== "interrupted") {
        onUnavailable?.(`Voice playback unavailable for ${locale}; shown visually.`);
      }
    };
    window.speechSynthesis.speak(utterance);
    return { status: "spoken" };
  } catch {
    return {
      status: "unsupported",
      note: "Speech synthesis failed on this device; shown visually.",
    };
  }
}
