export type PlatformKind = "windows" | "mac" | "android" | "ios" | "other";

export interface WisprGuide {
  platform: PlatformKind;
  platformLabel: string;
  pushToTalk: string;
  handsFree: string;
  instruction: string;
  docsUrl: string;
}

export function detectPlatform(): PlatformKind {
  if (typeof navigator === "undefined") return "other";
  const ua = navigator.userAgent.toLowerCase();
  if (ua.includes("android")) return "android";
  if (ua.includes("iphone") || ua.includes("ipad") || ua.includes("ipod")) return "ios";
  if (ua.includes("win")) return "windows";
  if (ua.includes("mac")) return "mac";
  return "other";
}

export function getWisprGuide(platform: PlatformKind = detectPlatform()): WisprGuide {
  const docsUrl = "https://docs.wisprflow.ai/articles/6409258247-starting-your-first-dictation";
  switch (platform) {
    case "windows":
      return {
        platform,
        platformLabel: "Windows",
        pushToTalk: "Ctrl + Win",
        handsFree: "Ctrl + Win + Space",
        instruction: "Focus the text box below, then hold Ctrl + Win (or press Ctrl + Win + Space) with Wispr Flow running. Or type/paste manually.",
        docsUrl,
      };
    case "mac":
      return {
        platform,
        platformLabel: "macOS",
        pushToTalk: "Fn",
        handsFree: "Fn + Space",
        instruction: "Focus the text box below, then hold Fn (or Fn + Space) with Wispr Flow running. Or type/paste manually.",
        docsUrl,
      };
    case "android":
      return {
        platform,
        platformLabel: "Android",
        pushToTalk: "Flow Keyboard / Bubble",
        handsFree: "Flow Bubble",
        instruction: "Tap inside the box to focus, then dictate using the Wispr Flow keyboard or floating Flow Bubble. Or type manually.",
        docsUrl,
      };
    case "ios":
      return {
        platform,
        platformLabel: "iOS",
        pushToTalk: "Flow Keyboard",
        handsFree: "Flow Mic",
        instruction: "Tap inside the box to focus, then use the Wispr Flow keyboard mic to dictate. Or type manually.",
        docsUrl,
      };
    default:
      return {
        platform,
        platformLabel: "Browser",
        pushToTalk: "Ctrl + Win / Fn",
        handsFree: "System Dictation",
        instruction: "Focus the text box below and trigger Wispr Flow (Ctrl + Win on Windows, Fn on Mac) or type/paste manually.",
        docsUrl,
      };
  }
}

export interface SampleTranscript {
  label: string;
  lang: string;
  text: string;
}

export const SAMPLE_TRANSCRIPTS: SampleTranscript[] = [
  { label: "Payment reminder", lang: "en-IN", text: "Payment reminder for Ramesh" },
  { label: "Recorded UPI", lang: "en-IN", text: "UPI payments" },
  { label: "Total expenses", lang: "en-IN", text: "Total expenses" },
  { label: "Compare sales", lang: "en-IN", text: "Compare this week and last week" },
  {
    label: "Split Sale (Telugu + EN)",
    lang: "te-IN",
    text: "రమేష్ అన్న, bill ₹500, ₹200 cash, ₹200 UPI, మిగతాది ఉధార్.",
  },
  {
    label: "Product Sale (Telugu)",
    lang: "te-IN",
    text: "పావు కిలో చక్కెర అమ్మాను, ₹20 నగదు",
  },
  {
    label: "Repayment (Hindi)",
    lang: "hi-IN",
    text: "रमेश ने पुराना उधार ₹50 नकद चुकाया",
  },
  {
    label: "Today Sales Query",
    lang: "te-IN",
    text: "Today sales ఎంత?",
  },
  {
    label: "Outstanding Credit Query",
    lang: "te-IN",
    text: "రమేష్ ఎంత ఇవ్వాలి?",
  },
];
