export const voiceLabels = {
  "en-IN": {
    dictate: "Focus & Dictate", send: "Send transcript", restate: "Restate full draft",
    confirm: "Confirm & Save", cancel: "Cancel", total: "Total Amount", cash: "Cash", credit: "Credit",
    newCustomer: "New customer name", addCustomer: "Add customer to draft",
  },
  "hi-IN": {
    dictate: "बोलने के लिए फ़ोकस करें", send: "ट्रांसक्रिप्ट भेजें", restate: "पूरा ड्राफ्ट दोबारा बताएं",
    confirm: "पुष्टि करें और सहेजें", cancel: "रद्द करें", total: "कुल राशि", cash: "नकद", credit: "उधार",
    newCustomer: "नए ग्राहक का नाम", addCustomer: "ग्राहक को ड्राफ्ट में जोड़ें",
  },
  "te-IN": {
    dictate: "ఫోకస్ చేసి మాట్లాడండి", send: "ట్రాన్స్‌క్రిప్ట్ పంపండి", restate: "మొత్తం డ్రాఫ్ట్ మళ్లీ చెప్పండి",
    confirm: "నిర్ధారించి సేవ్ చేయండి", cancel: "రద్దు చేయండి", total: "మొత్తం", cash: "నగదు", credit: "ఉధార్",
    newCustomer: "కొత్త కస్టమర్ పేరు", addCustomer: "కస్టమర్‌ను డ్రాఫ్ట్‌కు జోడించండి",
  },
} as const;

export type VoiceLabels = typeof voiceLabels[keyof typeof voiceLabels];
