
import re


THREAT_PATTERNS = {
    "threat": [
        (r"\b(threaten|threatening|hurt you|harm you|kill you)\b",
         "Direct English threat"),
        (r"\b(you will regret|watch your back|i will hurt you)\b",
         "English intimidation"),
        (r"\b(jaan se maar|maar dunga|maar dungi|maar denge)\b",
         "Hindi physical threat"),
        (r"\b(nuksan pahuchaunga|nuksan pahuchaungi|dekh lunga|dekh lungi)\b",
         "Hindi intimidation"),
        (r"\b(tujhe nahi chhodunga|tumhe nahi chhodunga|chhodunga nahi)\b",
         "Hindi threatening language"),
        (r"\b(dhamki de raha|dhamki de rahi|dhamki di hai|dhamki mil rahi)\b",
         "Threat in Hindi/Hinglish"),

        # Indirect English intimidation
        (r"\b(i know where you (live|study|work))\b.{0,60}\b(this is not over|you will see|just wait|you'll see)\b",
         "Location-based indirect intimidation"),
        (r"\b(this is not over|you will see|just wait and see|you'll regret this)\b",
         "Indirect threatening warning"),
        (r"\b(stay quiet|keep quiet|stay silent)\b.{0,60}\b(consequences|regret|sorry|trouble)\b",
         "Intimidation to silence someone"),
        (r"\b(don't cross me|do not cross me|you don't know what i can do)\b",
         "Intimidating language"),
        (r"\b(next time we meet|when i see you)\b.{0,60}\b(sorry|regret|consequences|trouble)\b",
         "Contextual intimidation"),

        # Hindi / Hinglish indirect intimidation
        (r"\b(chup reh|chup raho|bolna mat)\b.{0,60}\b(anjam|nuksan|dekh lena|bura hoga)\b",
         "Hindi intimidation"),
        (r"\b(achha nahi hoga|anjaam bura hoga|dekh lena)\b",
         "Indirect warning in Hindi"),
    ],

    "harassment": [
        (r"\b(abuse|harass|harassment|insult|bully|humiliate)\b",
         "Abusive behaviour"),
        (r"\b(keeps messaging|repeated unwanted messages|repeated unwanted calls)\b",
         "Repeated unwanted contact"),
        (r"\b(bar bar message|baar baar message|bar bar call|baar baar call)\b",
         "Repeated contact in Hinglish"),
        (r"\b(tang kar raha|tang kar rahi|pareshan kar raha|pareshan kar rahi)\b",
         "Harassment in Hindi"),
        (r"\b(gaali de raha|gaali de rahi|gandi baatein)\b",
         "Verbal abuse in Hindi"),
        (r"\b(roz message karta|roz call karta|lagatar message)\b",
         "Repeated unwanted communication"),
        (r"\b(unwanted messages|unwanted calls|online bullying)\b",
         "Unwanted communication"),
        (r"\b(stop|mana karne|mana kiya)\b.{0,50}\b(gaali|gali|abuse|insult|rude)\b",
         "Repeated verbal harassment"),
        (r"\b(won't stop|will not stop|keeps sending|bar bar)\b.{0,50}\b(rude|abusive|insulting|gaali|dms)\b",
         "Repeated abusive messages"),
        (r"\b(gaali deta|gaali deti|gaali dete|gaali dena)\b",
         "Verbal abuse in Hinglish"),
        (r"\b(rude dms|abusive dms|insulting messages)\b",
         "Abusive online messages"),
        (r"\b(keeps humiliating|repeatedly humiliating|making fun of me|mocking me)\b",
         "Repeated humiliation"),
    ],

    "blackmail": [
        (r"\b(blackmail|blackmailing|extort|extortion|pay me or)\b",
         "Blackmail or extortion"),
        (r"\b(leak your photos|share your private photos)\b",
         "Threat to expose private photos"),
        (r"\b(paise de warna|paisa do warna)\b",
         "Financial coercion in Hindi"),
        (r"\b(photo viral kar dunga|photo viral kar dungi)\b",
         "Threat to publish photos"),
        (r"\b(viral kar dunga|viral kar dungi)\b",
         "Threat to publish content"),
        (r"\b(paise nahi diye to|paisa nahi diya toh)\b",
         "Financial coercion"),
        (r"\b(warna sabko bata dunga|warna expose kar dunga)\b",
         "Threat-based coercion"),
        (r"\b(private photos leak karne ki dhamki)\b",
         "Threat to expose private content"),
        (r"\b(paise nahi diye|paisa nahi diya)\b.{0,60}\b(chats|photos|messages|sabko|viral|leak|bhej)\b",
         "Threat-based financial coercion"),
        (r"\b(chats|photos|messages)\b.{0,60}\b(sabko bhej|leak kar|viral kar|share kar)\b",
         "Threat to expose private content"),
    ],

    "stalking": [
        (r"\b(stalking|following you everywhere|tracking your location)\b",
         "Stalking or tracking"),
        (r"\b(mera peecha|mera picha|peecha kar raha|peecha kar rahi)\b",
         "Following in Hindi"),
        (r"\b(location track kar|ghar ke bahar intezar)\b",
         "Location monitoring or unwanted presence"),
        (r"\b(following me repeatedly|keeps following me)\b",
         "Repeated following"),
        (r"\b(meri location track|location trace kar raha)\b",
         "Location tracking in Hindi"),
        (r"\b(ghar tak aa raha|college tak follow)\b",
         "Unwanted physical following"),
        (r"\b(block(ed)?|blocked me)\b.{0,60}\b(new id|another id|different account|naye id|dusri id)\b",
         "Contact after blocking"),
        (r"\b(new id|another id|different account|naye id|dusri id)\b.{0,60}\b(message|contact|aa gaya|aa gayi|follow)\b",
         "Repeated unwanted contact through new account"),
    ],

    "impersonation": [
        (r"\b(fake profile|fake account|identity theft|impersonation)\b",
         "Fake identity or account"),
        (r"\b(meri fake id|mere naam se fake|fake id bana)\b",
         "Impersonation in Hindi"),
        (r"\b(mere naam ka account|meri photo se fake account)\b",
         "Identity misuse"),
        (r"\b(pretending to be me|posing as me)\b",
         "Online identity impersonation"),
    ],

    "privacy_violation": [
        (r"\b(private information leak|personal data leak|doxxing)\b",
         "Personal information exposure"),
        (r"\b(address leak|number leak|private photos leak)\b",
         "Private information exposure"),
        (r"\b(bina permission photo|without consent|private photos share)\b",
         "Possible privacy violation"),
        (r"\b(phone number leak|personal details shared)\b",
         "Personal data exposure"),
        (r"\b(meri details leak|mera number leak|address share kar diya)\b",
         "Privacy violation in Hindi"),
        (r"\b(shared my personal details|exposed my private information)\b",
         "Personal information exposure"),
        (r"\b(my number|mera number|phone number)\b.{0,60}\b(group|public|share|post|daal diya|dal diya)\b",
         "Unauthorized phone number sharing"),
        (r"\b(group|public)\b.{0,60}\b(my number|mera number|phone number)\b",
         "Phone number shared without permission"),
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

            if re.search(pattern, text, flags=re.IGNORECASE):
                matched_patterns.append({
                    "category": category,
                    "description": description
                })
                category_matched = True

        if category_matched:
            detected_categories.append(category)

    category_count = len(detected_categories)

    # Experimental heuristic, not a calibrated probability.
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
