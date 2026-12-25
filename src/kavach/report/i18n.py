"""EN/HI localization for rendered reports.

Chrome strings (headers, advisory, labels, reporting channels) are translated in
both languages. Evidence lines: English uses each tool's own summary (which keeps
dynamic detail like a domain's age or the impersonated brand); Hindi uses a static
per-``signal`` translation, falling back to the English summary for rare signals.
"""

from __future__ import annotations

from typing import Any

SEVERITY_EMOJI = {"high": "🔴", "medium": "🟠", "low": "🟡", "info": "🔵"}

_STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "header.high_risk": "🔴 HIGH RISK — strong signs this is a scam",
        "header.some_red_flags": "🟠 RED FLAGS FOUND — be careful",
        "header.no_red_flags_found": "🟡 NO RED FLAGS FOUND — but this is not a guarantee",
        "header.undetermined": "⚪ COULD NOT DETERMINE — not enough information",
        "advisory": (
            "This is an automated analysis, not a safety guarantee. Before sending any "
            "money or documents, verify directly with the company through its official "
            "website or careers page — not through links or numbers in the message."
        ),
        "what_we_found": "What we found:",
        "sources_checked": "Sources checked:",
        "source": "source",
        "report_intro": "If you believe this is a scam:",
        "channel.cybercrime": "File a complaint at https://cybercrime.gov.in",
        "channel.helpline": "Call the national cybercrime helpline: 1930",
    },
    "hi": {
        "header.high_risk": "🔴 अत्यधिक जोखिम — यह धोखाधड़ी के प्रबल संकेत हैं",
        "header.some_red_flags": "🟠 चेतावनी के संकेत मिले — सावधान रहें",
        "header.no_red_flags_found": "🟡 कोई खतरे के संकेत नहीं मिले — पर यह सुरक्षा की गारंटी नहीं है",
        "header.undetermined": "⚪ निर्णय नहीं हो सका — पर्याप्त जानकारी नहीं",
        "advisory": (
            "यह एक स्वचालित विश्लेषण है, सुरक्षा की गारंटी नहीं। कोई भी पैसा या दस्तावेज़ भेजने से "
            "पहले कंपनी की आधिकारिक वेबसाइट या करियर पेज पर सीधे सत्यापित करें — संदेश में दिए गए "
            "लिंक या नंबर के ज़रिए नहीं।"
        ),
        "what_we_found": "हमें यह मिला:",
        "sources_checked": "जाँचे गए स्रोत:",
        "source": "स्रोत",
        "report_intro": "यदि आपको लगता है कि यह धोखाधड़ी है:",
        "channel.cybercrime": "cybercrime.gov.in पर शिकायत दर्ज करें",
        "channel.helpline": "राष्ट्रीय साइबर क्राइम हेल्पलाइन पर कॉल करें: 1930",
    },
}

# Static Hindi phrasing per evidence signal (English uses the tool's own summary).
_SIGNAL_HI: dict[str, str] = {
    "upfront_payment_request": "जॉइनिंग से पहले पैसे (डिपॉज़िट/फीस) माँगे जा रहे हैं — असली "
    "नियोक्ता उम्मीदवार से कभी शुल्क नहीं लेते।",
    "sensitive_data_request": "संवेदनशील जानकारी (आधार, बैंक, UPI, OTP, कार्ड) माँगी जा रही है।",
    "no_interview_offer": "बिना असली इंटरव्यू के नौकरी/तुरंत चयन का दावा।",
    "unrealistic_pay": "बहुत कम काम के बदले असामान्य रूप से ऊँची या 'रोज़ाना' कमाई का वादा।",
    "urgency_pressure": "जल्दबाज़ी/सीमित समय का दबाव बनाया जा रहा है।",
    "informal_contact_channel": "हायरिंग केवल WhatsApp/Telegram के ज़रिए — आधिकारिक माध्यम से नहीं।",
    "free_email_sender": "भर्ती संपर्क कंपनी के डोमेन के बजाय मुफ़्त ईमेल सेवा से है।",
    "lookalike_match": "डोमेन किसी जानी-मानी कंपनी से मिलता-जुलता है — संभावित नकल/धोखा।",
    "domain_age_days": "डोमेन बहुत नया है; धोखाधड़ी वाली साइटें अक्सर एकदम नई होती हैं।",
    "no_mx": "डोमेन पर कोई मेल सर्वर नहीं — असली कंपनी के लिए असामान्य।",
    "no_https": "लिंक HTTPS का उपयोग नहीं करता, इसलिए कनेक्शन सुरक्षित नहीं है।",
    "ip_host": "लिंक डोमेन के बजाय सीधे IP पते पर जाता है — फ़िशिंग का आम संकेत।",
    "credential_in_url": "लिंक के पते में '@' है, जो असली गंतव्य को छुपा सकता है।",
    "shortener": "लिंक शॉर्टनर का उपयोग करता है, जो असली गंतव्य छुपाता है।",
    "suspicious_tld": "लिंक ऐसे डोमेन का उपयोग करता है जो अक्सर धोखाधड़ी में इस्तेमाल होता है।",
    "punycode_host": "लिंक का पता किसी असली ब्रांड की नकल कर सकता है (punycode)।",
    "similar_known_scam": "यह एक ज्ञात धोखाधड़ी पैटर्न से मिलता-जुलता है।",
    "relevant_advisory": "यह आधिकारिक सलाह/चेतावनी से मेल खाता है।",
    "no_web_presence": "इस कंपनी की कोई स्पष्ट वेब उपस्थिति नहीं मिली।",
    "sender_domain_mismatch": "संपर्क का ईमेल डोमेन कंपनी की सार्वजनिक वेब उपस्थिति से मेल नहीं खाता।",
}


def t(lang: str, key: str) -> str:
    table = _STRINGS.get(lang, _STRINGS["en"])
    return table.get(key) or _STRINGS["en"][key]


def localize_summary(lang: str, evidence: dict[str, Any]) -> str:
    if lang == "hi":
        return _SIGNAL_HI.get(evidence["signal"]) or evidence["summary"]
    return evidence["summary"]
