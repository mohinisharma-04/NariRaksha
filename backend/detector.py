
import re

THREAT_PATTERNS = {
    "threat": [
        (r"\b(threaten|hurt you|harm you|kill you)\b", "Direct English threat"),
        (r"\b(you will regret|watch your back)\b", "Intimidation"),
        (r"\b(jaan se maar|maar dunga|maar dungi|maar denge)\b", "Hindi physical threat"),
        (r"\b(nuksan pahuchaunga|nuksan pahuchaungi|dekh lunga|dekh lungi)\b", "Hindi intimidation"),
    ],

    "harassment": [
        (r"\b(abuse|harass|insult|bully|humiliate)\b", "Abusive behaviour"),
        (r"\b(keeps messaging|repeated unwanted messages|repeated unwanted calls)\b", "Repeated unwanted contact"),
        (r"\b(bar bar message|baar baar message|bar bar call|baar baar call)\b", "Repeated contact in Hinglish"),
        (r"\b(tang kar raha|tang kar rahi|pareshan kar raha|pareshan kar rahi)\b", "Harassment in Hindi"),
        (r"\b(gaali de raha|gaali de rahi|gandi baatein)\b", "Verbal abuse in Hindi"),
    ],

    "blackmail": [
        (r"\b(blackmail|extort|pay me or)\b", "Blackmail or extortion"),
        (r"\b(leak your photos|share your private photos)\b", "Threat to expose private photos"),
        (r"\b(paise de warna|paisa do warna)\b", "Financial coercion in Hindi"),
        (r"\b(photo viral kar dunga|photo viral kar dungi)\b", "Threat to publish photos"),
        (r"\b(viral kar dunga|viral kar dungi)\b", "Threat to publish content"),
    ],

    "stalking": [
        (r"\b(stalking|following you everywhere|tracking your location)\b", "Stalking or tracking"),
        (r"\b(mera peecha|mera picha|peecha kar raha|peecha kar rahi)\b", "Following in Hindi"),
        (r"\b(location track kar|ghar ke bahar intezar)\b", "Location monitoring or unwanted presence"),
    ],

    "impersonation": [
        (r"\b(fake profile|fake account|identity theft|impersonation)\b", "Fake identity or account"),
        (r"\b(meri fake id|mere naam se fake|fake id bana)\b", "Impersonation in Hindi"),
    ],

    "privacy_violation": [
        (r"\b(private information leak|personal data leak|doxxing)\b", "Personal information exposure"),
        (r"\b(address leak|number leak|private photos leak)\b", "Private information exposure"),
        (r"\b(bina permission photo|without consent|private photos share)\b", "Possible privacy violation"),
    ]
}

def detect_threats(message: str):
    if not isinstance(message, str) or not message.strip():
        return {
            "detected": False,
            "categories": [],
            "risk_level": "low",
            "confidence": 0.0,
            "matched_patterns": []
        }

    text = re.sub(r"\s+", " ", message.lower()).strip()

    detected_categories = []
    matched_patterns = []

    for category, patterns in THREAT_PATTERNS.items():
        category_matched = False

        for pattern, description in patterns:
            if re.search(pattern, text):
                matched_patterns.append({
                    "category": category,
                    "description": description
                })
                category_matched = True

        if category_matched:
            detected_categories.append(category)

    category_count = len(detected_categories)

    # Experimental rule-based score, not a calibrated probability.
    confidence = min(category_count * 0.20, 0.90)

    high_risk_categories = {
        "threat",
        "blackmail",
        "privacy_violation"
    }

    if high_risk_categories.intersection(detected_categories):
        risk_level = "high"
    elif detected_categories:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "detected": bool(detected_categories),
        "categories": detected_categories,
        "risk_level": risk_level,
        "confidence": round(confidence, 2),
        "matched_patterns": matched_patterns
    }