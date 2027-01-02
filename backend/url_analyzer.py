
import re
import ipaddress
from urllib.parse import urlparse


URL_PATTERN = re.compile(
    r"""(?i)\b(?:https?://|www\.)[^\s<>"']+|
    \b(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/[^\s<>"']*)?""",
    re.VERBOSE
)

SHORTENED_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "cutt.ly",
    "shorturl.at",
    "ow.ly"
}


def analyze_urls(message: str):
    matches = URL_PATTERN.findall(message or "")

    results = []
    seen = set()

    for raw_url in matches[:10]:
        cleaned = raw_url.rstrip(".,!?;:)]}")

        if cleaned in seen:
            continue

        seen.add(cleaned)

        url = cleaned

        if url.lower().startswith("www."):
            url = "https://" + url
        elif "://" not in url:
            url = "https://" + url

        indicators = []

        try:
            parsed = urlparse(url)
            hostname = (parsed.hostname or "").lower()

            if not hostname:
                continue

            if parsed.username or parsed.password:
                indicators.append("embedded_credentials")

            if hostname in SHORTENED_DOMAINS:
                indicators.append("shortened_url")

            try:
                ipaddress.ip_address(hostname)
                indicators.append("ip_address_domain")
            except ValueError:
                pass

            if "xn--" in hostname:
                indicators.append("punycode_domain")

            if parsed.scheme.lower() == "http":
                indicators.append("insecure_http")

            suspicious = bool(indicators)

            results.append({
                "url": cleaned,
                "domain": hostname,
                "suspicious": suspicious,
                "indicators": indicators
            })

        except (ValueError, TypeError):
            continue

    return {
        "urls_found": len(results),
        "suspicious_urls": sum(
            1 for item in results if item["suspicious"]
        ),
        "results": results,
        "note": (
            "Heuristic URL analysis only. "
            "This does not verify live website reputation."
        )
    }
