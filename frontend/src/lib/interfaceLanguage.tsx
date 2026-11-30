import { useEffect } from "react";
import { useAuth } from "@/contexts/AuthContext";

const translations = {
  "Dashboard": ["డాష్‌బోర్డ్", "डैशबोर्ड"],
  "Home": ["హోమ్", "होम"],
  "Transactions": ["లావాదేవీలు", "लेन-देन"],
  "Transaction History": ["లావాదేవీల చరిత్ర", "लेन-देन का इतिहास"],
  "Customers": ["కస్టమర్లు", "ग्राहक"],
  "Inventory": ["సరుకుల నిల్వ", "स्टॉक"],
  "Simulated SMS": ["నమూనా SMS", "नमूना SMS"],
  "Simulated SMS reconciliation": ["నమూనా SMS సరిపోలిక", "नमूना SMS मिलान"],
  "Settings": ["సెట్టింగులు", "सेटिंग्स"],
  "Logout": ["లాగ్ అవుట్", "लॉग आउट"],
  "More": ["మరిన్ని", "और"],
  "Voice": ["వాయిస్", "आवाज़"],
  "Welcome back": ["స్వాగతం", "स्वागत है"],
  "Total Sales": ["మొత్తం అమ్మకాలు", "कुल बिक्री"],
  "Cash Collected": ["అందిన నగదు", "मिली नकदी"],
  "UPI Recorded": ["నమోదైన UPI", "दर्ज UPI"],
  "Outstanding Credit": ["పెండింగ్ బాకీ", "बकाया उधार"],
  "Today's Expenses": ["ఈరోజు ఖర్చులు", "आज का खर्च"],
  "Expenses for selected dates": ["ఎంచుకున్న తేదీల ఖర్చులు", "चुनी हुई तारीखों का खर्च"],
  "Record Repayment": ["తిరిగి చెల్లింపును నమోదు చేయండి", "उधार की वसूली दर्ज करें"],
  "Recent Transactions": ["ఇటీవలి లావాదేవీలు", "हाल के लेन-देन"],
  "From": ["నుండి", "से"],
  "To": ["వరకు", "तक"],
  "All": ["అన్నీ", "सभी"],
  "Cash": ["నగదు", "नकद"],
  "Credit": ["బాకీ", "उधार"],
  "UPI": ["UPI", "UPI"],
  "Sale": ["అమ్మకం", "बिक्री"],
  "Expense": ["ఖర్చు", "खर्च"],
  "Repayment": ["తిరిగి చెల్లింపు", "उधार की वसूली"],
  "Close receipt": ["రసీదు మూసివేయండి", "रसीद बंद करें"],
  "Pending verification": ["ధృవీకరణ పెండింగ్", "सत्यापन बाकी"],
  "Search customers": ["కస్టమర్లను వెతకండి", "ग्राहक खोजें"],
  "Add Customer": ["కస్టమర్‌ను జోడించండి", "ग्राहक जोड़ें"],
  "Business name": ["దుకాణం పేరు", "दुकान का नाम"],
  "Preferred language": ["ఇంటర్‌ఫేస్ భాష", "इंटरफ़ेस की भाषा"],
  "Save profile": ["ప్రొఫైల్ సేవ్ చేయండి", "प्रोफ़ाइल सहेजें"],
  "Profile saved.": ["ప్రొఫైల్ సేవ్ అయింది.", "प्रोफ़ाइल सहेजी गई।"],
  "Download workspace JSON": ["దుకాణం డేటా డౌన్‌లోడ్ (JSON)", "दुकान का डेटा डाउनलोड करें (JSON)"],
  "Adjust stock by voice": ["మాట్లాడి నిల్వ మార్చండి", "बोलकर स्टॉक बदलें"],
  "Search inventory": ["సరుకులను వెతకండి", "स्टॉक खोजें"],
  "No matching products": ["సరిపోలే సరుకులు లేవు", "कोई सामान नहीं मिला"],
  "Customer name": ["కస్టమర్ పేరు", "ग्राहक का नाम"],
  "Save customer name": ["కస్టమర్ పేరును సేవ్ చేయండి", "ग्राहक का नाम सहेजें"],
  "Reversed": ["రివర్స్ అయింది", "वापस किया गया"],
  "Low stock": ["తక్కువ నిల్వ", "कम स्टॉक"],
  "No low-stock products": ["తక్కువ నిల్వ ఉన్న సరుకులు లేవు", "किसी सामान का स्टॉक कम नहीं है"],
  "No transactions in this period": ["ఈ సమయంలో లావాదేవీలు లేవు", "इस अवधि में कोई लेन-देन नहीं है"],
  "Could not load this section": ["ఈ విభాగాన్ని లోడ్ చేయలేకపోయాం", "यह भाग लोड नहीं हो सका"],
  "Net Cash Flow": ["నికర నగదు ప్రవాహం", "शुद्ध नकदी प्रवाह"],
  "Cash vs UPI Breakdown": ["నగదు, UPI వివరాలు", "नकद और UPI का विवरण"],
  "Amount": ["మొత్తం", "राशि"],
  "New Sale (Voice)": ["మాట్లాడి అమ్మకం నమోదు", "बोलकर बिक्री दर्ज करें"],
  "Record Payment": ["చెల్లింపు నమోదు", "भुगतान दर्ज करें"],
  "Product name": ["సరుకు పేరు", "सामान का नाम"],
  "Stock unit": ["కొలత యూనిట్", "माप की इकाई"],
  "Add product": ["సరుకు జోడించండి", "सामान जोड़ें"],
  "Synthetic SMS": ["నమూనా SMS", "नमूना SMS"],
  "Ready": ["సిద్ధం", "तैयार"],
  "Validated": ["సరిచూశాం", "जाँच पूरी"],
  "Needs clarification": ["మరింత సమాచారం కావాలి", "और जानकारी चाहिए"],
  "Search existing customers": ["ఉన్న కస్టమర్లను వెతకండి", "मौजूदा ग्राहक खोजें"],
  "Reminder preview": ["రిమైండర్ ఎలా కనిపిస్తుందో చూడండి", "रिमाइंडर का पूर्वावलोकन"],
  "Approve and open WhatsApp": ["ఆమోదించి WhatsApp తెరవండి", "मंज़ूरी दें और WhatsApp खोलें"],
} as const;

type Label = keyof typeof translations;

export function useInterfaceLanguage() {
  const { session } = useAuth();
  const code = session?.locale.split("-")[0];
  const locale: "en" | "te" | "hi" = code === "te" || code === "hi" ? code : "en";
  function label(text: Label): string {
    return locale === "en" ? text : translations[text][locale === "te" ? 0 : 1];
  }
  return { locale, label };
}

export function DocumentLanguage() {
  const { locale } = useInterfaceLanguage();
  useEffect(() => { document.documentElement.lang = locale; }, [locale]);
  return null;
}
