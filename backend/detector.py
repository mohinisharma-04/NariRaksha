
import re

THREAT_PATTERNS = {
    "threat": [
        r"\b(threaten|hurt you|harm you)\b",
        r"\b(you will regret|watch your back)\b"
    ],
    "harassment": [
        r"\b(abuse|harass|insult|bully)\b",
        r"\b(stop messaging me|leave me alone)\b"
    ],
    "blackmail": [
        r"\b(blackmail|extort|pay me or)\b",
        r"\b(leak your photos|share your private)\b"
    ]
}


def detect_threats(message: str):
    if not message or not message.strip():
        return {
            "detected": False,
            "categories": [],
            "risk_level": "low",
            "confidence": 0.0
        }

    text = message.lower()
    detected_categories = []

    for category, patterns in THREAT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text):
                detected_categories.append(category)
                break

    confidence = min(len(detected_categories) * 0.30, 0.90)

    if "threat" in detected_categories or "blackmail" in detected_categories:
        risk_level = "high"
    elif detected_categories:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "detected": bool(detected_categories),
        "categories": detected_categories,
        "risk_level": risk_level,
        "confidence": round(confidence, 2)
    }
