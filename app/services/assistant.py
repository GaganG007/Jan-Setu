import os
import urllib.request
import urllib.error
import json
from typing import Any

MESSAGES = {
    "en": {
        "no_match": "I could not confidently match that question to a scheme in the current catalogue. Try naming the scheme or describing the type of support you need.",
        "empty": "I do not have enough verified information to answer that. Please check the official scheme source before acting.",
        "intro": "Here is the relevant information currently recorded in JanSethu:",
        "not_verified": "This record is marked for manual verification. Do not treat it as a confirmed eligibility decision.",
        "disclaimer": "JanSethu provides guidance only; the scheme authority makes the official eligibility decision."
    },
    "kn": {
        "no_match": "ಈ ಪ್ರಶ್ನೆಗೆ ಪ್ರಸ್ತುತ ಪಟ್ಟಿಯಲ್ಲಿ ಖಚಿತವಾಗಿ ಹೊಂದುವ ಯೋಜನೆ ಸಿಗಲಿಲ್ಲ. ಯೋಜನೆಯ ಹೆಸರನ್ನು ಅಥವಾ ಬೇಕಾದ ನೆರವಿನ ಪ್ರಕಾರವನ್ನು ತಿಳಿಸಿ.",
        "empty": "ಇದಕ್ಕೆ ಉತ್ತರಿಸಲು ಸಾಕಷ್ಟು ಪರಿಶೀಲಿತ ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ. ಕ್ರಮ ಕೈಗೊಳ್ಳುವ ಮೊದಲು ಅಧಿಕೃತ ಯೋಜನಾ ಮೂಲವನ್ನು ಪರಿಶೀಲಿಸಿ.",
        "intro": "ಜನಸೇತು ಪಟ್ಟಿಯಲ್ಲಿ ಪ್ರಸ್ತುತ ಲಭ್ಯವಿರುವ ಸಂಬಂಧಿತ ಮಾಹಿತಿ:",
        "not_verified": "ಈ ದಾಖಲೆಗೆ ಕೈಯಾರೆ ಪರಿಶೀಲನೆ ಅಗತ್ಯ. ಇದನ್ನು ಖಚಿತ ಅರ್ಹತಾ ನಿರ್ಧಾರವೆಂದು ಪರಿಗಣಿಸಬೇಡಿ.",
        "disclaimer": "ಜನಸೇತು ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ ನೀಡುತ್ತದೆ; ಅಧಿಕೃತ ಅರ್ಹತಾ ನಿರ್ಧಾರವನ್ನು ಯೋಜನಾ ಪ್ರಾಧಿಕಾರ ಮಾಡುತ್ತದೆ."
    },
    "hi": {
        "no_match": "वर्तमान सूची में इस प्रश्न से मेल खाने वाली योजना निश्चित रूप से नहीं मिली। योजना का नाम या सहायता का प्रकार बताकर पूछें।",
        "empty": "इसका उत्तर देने के लिए पर्याप्त सत्यापित जानकारी उपलब्ध नहीं है। कोई कदम उठाने से पहले आधिकारिक योजना स्रोत देखें।",
        "intro": "जनसेतु सूची में वर्तमान में उपलब्ध संबंधित जानकारी:",
        "not_verified": "इस रिकॉर्ड को मैन्युअल सत्यापन की आवश्यकता है। इसे पात्रता का अंतिम निर्णय न मानें।",
        "disclaimer": "जनसेतु केवल मार्गदर्शन देता है; आधिकारिक पात्रता निर्णय संबंधित योजना प्राधिकरण करता है।"
    }
}

def _rank_scheme(query: str, scheme: dict[str, Any]) -> int:
    query_tokens = {token.casefold() for token in query.replace("-", " ").split() if len(token) > 2}
    text = " ".join([
        scheme.get("name", ""),
        scheme.get("description", ""),
        scheme.get("category", ""),
        scheme.get("state", ""),
        " ".join(scheme.get("audiences", [])),
        " ".join(scheme.get("benefits", "").split()),
    ]).casefold()
    return sum(1 for token in query_tokens if token in text)

def answer_question(query: str, language: str, schemes: list[dict[str, Any]]) -> dict[str, Any]:
    language = language if language in MESSAGES else "en"
    ranked = sorted(
        (( _rank_scheme(query, scheme), scheme) for scheme in schemes),
        key=lambda item: item[0],
        reverse=True,
    )
    relevant = [scheme for score, scheme in ranked if score > 0][:3]
    if not relevant:
        return {"answer": MESSAGES[language]["no_match"], "sources": [], "mode": "catalogue_fallback"}

    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if api_key:
        context = [{
            "name": scheme.get("name"),
            "description": scheme.get("description"),
            "benefits": scheme.get("benefits"),
            "criteria": scheme.get("criteria"),
            "exclusions": scheme.get("exclusions"),
            "documents": scheme.get("documents"),
            "steps": scheme.get("steps"),
            "verification_status": scheme.get("verification_status"),
            "source": (scheme.get("sources") or [{}])[0].get("url"),
        } for scheme in relevant]
        system = (
            "You are JanSethu, a careful Indian public-benefits information assistant. "
            "Use only the supplied scheme records. Do not invent eligibility, benefits, documents, dates, "
            "or application status. Distinguish verified records from manual-review records. Never say a "
            "person is officially eligible. Explain unknown conditions and cite the provided source URLs. "
            "Answer in the requested language: " + {"en":"English","kn":"Kannada","hi":"Hindi"}[language] + "."
        )
        payload = {
            "model": model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": "Question: " + query + "\nScheme records: " + json.dumps(context, ensure_ascii=False)}
            ]
        }
        try:
            request = urllib.request.Request(
                base_url.rstrip("/") + "/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=12) as response:
                data = json.loads(response.read().decode("utf-8"))
            answer = data["choices"][0]["message"]["content"].strip()
            if answer:
                return {
                    "answer": answer,
                    "sources": [
                        {"name": scheme.get("name"), "url": (scheme.get("sources") or [{}])[0].get("url")}
                        for scheme in relevant
                    ],
                    "mode": "grounded_llm",
                }
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError, IndexError):
            pass

    lines = [MESSAGES[language]["intro"]]
    for scheme in relevant:
        translations = scheme.get("translations", {}).get(language, {})
        name = translations.get("name", scheme.get("name", ""))
        description = translations.get("description", scheme.get("description", ""))
        lines.append(f"• {name}: {description}")
        if scheme.get("verification_status") != "verified":
            lines.append(MESSAGES[language]["not_verified"])
    lines.append(MESSAGES[language]["disclaimer"])
    return {
        "answer": "\n\n".join(lines),
        "sources": [
            {"name": scheme.get("name"), "url": (scheme.get("sources") or [{}])[0].get("url")}
            for scheme in relevant
        ],
        "mode": "catalogue_fallback",
    }
