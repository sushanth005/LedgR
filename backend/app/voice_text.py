"""Speech-ready text for supported voice locales. This module produces text only."""
from .common import normalized

LANGUAGES = {"en": "en-IN", "hi": "hi-IN", "te": "te-IN"}

PHRASES = {
    "reminder_review": ("Review this payment reminder before sharing.",
                        "साझा करने से पहले भुगतान रिमाइंडर देखें।", "పంచుకునే ముందు ఈ చెల్లింపు గుర్తును చూడండి."),
    "reminder_no_balance": ("This customer has no outstanding balance.",
                            "इस ग्राहक का कोई बकाया नहीं है।", "ఈ కస్టమర్‌కు బాకీ లేదు."),
    "stock_adjustment_review": ("Review the stock change before approving it.",
                               "मंज़ूरी देने से पहले स्टॉक बदलाव देखें।", "ఆమోదించే ముందు స్టాక్ మార్పును చూడండి."),
    "stock_adjustment_missing": ("Use one tracked product and an exact quantity with its unit.",
                                "एक ट्रैक किए गए उत्पाद की सही मात्रा और इकाई बताएं।",
                                "ఒక ట్రాక్ చేసిన వస్తువు, ఖచ్చితమైన పరిమాణం మరియు యూనిట్ చెప్పండి."),
    "low_stock": ("{count} tracked products are at or below their stock threshold.",
                  "{count} उत्पाद अपने स्टॉक स्तर की सीमा पर या उससे नीचे हैं।",
                  "{count} వస్తువుల స్టాక్ కనీస పరిమితి వద్ద లేదా దాని కంటే తక్కువగా ఉంది."),
    "review_reversal": ("Select a transaction to review its reversal.",
                        "रद्द करने से पहले लेन-देन चुनकर उसकी जाँच करें।",
                        "రద్దు చేసే ముందు లావాదేవీని ఎంచుకుని చూడండి."),
    "review": ("Review the {amount} transaction and confirm when ready.",
               "{amount} के लेन-देन की जाँच करें और पुष्टि करें।",
               "{amount} లావాదేవీని చూసి నిర్ధారించండి."),
    "review_credit": ("Review the {amount} sale. It adds {credit} to {name}'s balance.",
                      "{amount} की बिक्री जाँचें। {name} के खाते में {credit} उधार जुड़ेगा।",
                      "{amount} అమ్మకాన్ని చూడండి. {name} బాకీకి {credit} చేరుతుంది."),
    "clarify": ("I need one more detail before you can confirm. {detail}",
                "पुष्टि करने से पहले एक और जानकारी चाहिए।",
                "నిర్ధారించే ముందు ఇంకొక వివరాన్ని చెప్పండి."),
    "saved": ("Saved the {amount} transaction.", "{amount} का लेन-देन दर्ज हो गया।",
              "{amount} లావాదేవీ నమోదు అయింది."),
    "cancelled": ("Draft cancelled.", "ड्राफ्ट रद्द कर दिया गया है।", "డ్రాఫ్ట్ రద్దయింది."),
    "expired": ("This draft expired.", "इस ड्राफ्ट की समय सीमा समाप्त हो गई।", "ఈ డ్రాఫ్ట్ గడువు ముగిసింది."),
    "sales": ("Recorded sales are {amount}.", "दर्ज बिक्री {amount} है।", "నమోదైన అమ్మకాలు {amount}."),
    "expenses": ("Recorded expenses are {amount}.", "दर्ज खर्च {amount} है।", "నమోదైన ఖర్చులు {amount}."),
    "cash": ("Cash collected is {amount}.", "{amount} नकद प्राप्त हुआ।", "{amount} నగదు అందింది."),
    "upi": ("UPI payments recorded are {amount}.", "दर्ज यूपीआई भुगतान {amount} है।", "నమోదైన యూపీఐ చెల్లింపులు {amount}."),
    "credit": ("Outstanding credit is {amount}.", "कुल बकाया {amount} है।", "మొత్తం బాకీ {amount}."),
    "customer_credit": ("{name} owes {amount}.", "{name} का बकाया {amount} है।", "{name} బాకీ {amount}."),
    "history": ("I found {count} recent transactions for {name}.",
                "{name} के {count} हाल के लेन-देन मिले।", "{name} కోసం {count} ఇటీవలి లావాదేవీలు దొరికాయి."),
    "price": ("The catalog price for {name} is {amount} per {unit}.",
              "{name} की दर्ज कीमत {amount} प्रति {unit} है।",
              "{name} ధర ప్రతి {unit}కు {amount}."),
    "select": ("Which {entity} did you mean?", "कौन सा नाम चुनना है?", "ఏ పేరు ఎంచుకోవాలి?"),
    "advance_unavailable": ("Customer advances are unavailable in this prototype.",
                            "इस संस्करण में ग्राहक की अग्रिम राशि दर्ज नहीं की जा सकती।",
                            "ఈ వెర్షన్‌లో కస్టమర్ ముందస్తు చెల్లింపును నమోదు చేయలేరు."),
    "unavailable": ("There is no recorded result for that request.", "इस अनुरोध का कोई दर्ज परिणाम नहीं है।",
                    "ఈ ప్రశ్నకు నమోదైన ఫలితం లేదు।"),
    "compare": ("Sales this week are {amount}. Sales last week were {previous}.",
                "इस हफ्ते बिक्री {amount} है। पिछले हफ्ते बिक्री {previous} थी।",
                "ఈ వారం అమ్మకాలు {amount}. గత వారం అమ్మకాలు {previous}."),
    "amount_required": ("What is the exact total?", "कुल रकम कितनी है?", "మొత్తం ఎంత?"),
    "amount_clarification": ("Say one exact amount for each payment field.",
                             "हर भुगतान के लिए एक सही रकम बताइए।", "ప్రతి చెల్లింపుకు ఒక ఖచ్చితమైన మొత్తం చెప్పండి."),
    "payment_required": ("How was it paid?", "भुगतान कैसे किया गया?", "ఎలా చెల్లించారు?"),
    "product_quantity": ("What is the exact quantity?", "सही मात्रा कितनी है?", "ఖచ్చితమైన పరిమాణం ఎంత?"),
    "invalid_split": ("The payments do not add up to the total.",
                      "भुगतान का जोड़ कुल रकम के बराबर नहीं है।", "చెల్లింపుల మొత్తం సరిపోలడం లేదు."),
    "insufficient_receivable": ("The repayment exceeds the amount due.",
                                "भुगतान बकाया रकम से अधिक है।", "తిరిగి చెల్లించిన మొత్తం బాకీ కంటే ఎక్కువ."),
    "top_products": ("{name} leads recorded product sales at {amount}.",
                     "दर्ज उत्पाद बिक्री में {name} सबसे आगे है, {amount}।",
                     "నమోదైన వస్తువుల అమ్మకాల్లో {name} ముందుంది, {amount}."),
    "stock_unavailable": ("Stock levels are unavailable.", "स्टॉक की जानकारी उपलब्ध नहीं है।",
                          "నిల్వ సమాచారం అందుబాటులో లేదు."),
}


def language(transcript="", locale=None):
    if locale:
        return locale.split("-")[0]
    if any("\u0c00" <= char <= "\u0c7f" for char in transcript):
        return "te"
    if any("\u0900" <= char <= "\u097f" for char in transcript):
        return "hi"
    words = set(normalized(transcript).split())
    if words & {"ivala", "eeroju", "entha", "ammakalu", "rendu", "vandalu", "mottam", "migatadi"}:
        return "te"
    if words & {"aaj", "kitna", "kitni", "kitne", "sau", "nakad", "bikri", "kharch"}:
        return "hi"
    return "en"


def speak(lang, phrase, *, paise=None, prior_paise=None, credit_paise=None, **values):
    index = tuple(LANGUAGES).index(lang)
    rupee = ("rupees", "रुपये", "రూపాయలు")[index]
    small_unit = ("paise", "पैसे", "పైసలు")[index]
    conjunction = ("and", "और", "మరియు")[index]
    negative = ("minus", "माइनस", "మైనస్")[index]

    def amount(value):
        whole, fractional = divmod(abs(value), 100)
        result = f"{whole} {rupee}"
        if fractional:
            result += f" {conjunction} {fractional} {small_unit}"
        return f"{negative} {result}" if value < 0 else result

    if paise is not None:
        values["amount"] = amount(paise)
    if prior_paise is not None:
        values["previous"] = amount(prior_paise)
    if credit_paise is not None:
        values["credit"] = amount(credit_paise)
    return {"text": PHRASES[phrase][index].format(**values), "locale": LANGUAGES[lang]}
