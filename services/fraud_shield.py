"""Rule-based scam indicator analysis for the SWYNEX demo application.

This module does not verify a sender, visit URLs, or determine with certainty
whether a message is fraudulent. It only highlights common warning signs.
"""

import re
from urllib.parse import urlparse


SENSITIVE_REQUEST_PATTERNS = {
    "OTP request": r"\b(otp|one[- ]time password|verification code)\b",
    "PIN or UPI PIN request": r"\b(pin|upi pin|atm pin)\b",
    "Password request": r"\b(password|passcode|login credentials)\b",
    "Card security details request": r"\b(cvv|cvc|card number|expiry date)\b",
}

URGENCY_PATTERNS = [
    r"\b(account|card|upi)\b.{0,35}\b(block|suspend|freeze|deactivat)\w*\b",
    r"\b(immediately|urgent|within\s+\d+\s+(minutes?|hours?)|today only|last warning)\b",
    r"\b(verify|update|confirm)\b.{0,45}\b(now|immediately|urgent)\b",
]

REWARD_PATTERNS = [
    r"\b(you have won|congratulations|claim your prize|cashback|free gift|lottery|reward)\b",
    r"\b(guaranteed return|double your money|easy money)\b",
]

PAYMENT_PATTERNS = [
    r"\b(send|transfer|pay)\b.{0,45}\b(money|amount|rupees|rs\.?|upi)\b",
    r"\b(scan|pay)\b.{0,30}\b(qr|code)\b",
]

URL_PATTERN = re.compile(r"https?://[^\s<>\]\[()]+|www\.[^\s<>\]\[()]+", re.IGNORECASE)


def _extract_urls(message: str):
    """Extract URL-like strings without opening or requesting them."""
    found = []
    for raw_url in URL_PATTERN.findall(message or ""):
        cleaned = raw_url.rstrip(".,!?;:")
        if cleaned.lower().startswith("www."):
            cleaned = "http://" + cleaned
        if cleaned not in found:
            found.append(cleaned)
    return found


def _url_warnings(url: str):
    warnings = []
    parsed = urlparse(url)
    hostname = (parsed.hostname or "").lower()

    if not hostname:
        warnings.append("The link could not be parsed clearly.")
        return warnings

    if parsed.scheme != "https":
        warnings.append("The link does not use HTTPS encryption.")

    if re.search(r"\d{1,3}(?:\.\d{1,3}){3}", hostname):
        warnings.append("The link uses an IP address instead of a normal domain name.")

    if hostname.startswith("xn--") or ".xn--" in hostname:
        warnings.append("The domain uses encoded characters; check it carefully.")

    if hostname.count("-") >= 3:
        warnings.append("The domain contains several hyphens, which can be used in deceptive links.")

    if len(hostname) > 45:
        warnings.append("The domain name is unusually long.")

    if parsed.username or parsed.password:
        warnings.append("The link contains user-information fields before the domain.")

    return warnings


def analyze_scam_message(message: str):
    """Return warning indicators and cautious next steps for a message."""
    if not isinstance(message, str) or not message.strip():
        return {
            "status": "No message provided",
            "risk_level": "Unknown",
            "risk_score": 0,
            "indicators": [],
            "urls": [],
            "recommendations": ["Paste a message to analyze its wording and links."],
            "disclaimer": "This tool checks common warning signs only; it cannot confirm authenticity.",
        }

    text = message.strip()
    lowered = text.lower()
    indicators = []

    for label, pattern in SENSITIVE_REQUEST_PATTERNS.items():
        if re.search(pattern, lowered):
            indicators.append(
                f"{label}: the message mentions sensitive banking credentials."
            )

    if any(re.search(pattern, lowered) for pattern in URGENCY_PATTERNS):
        indicators.append("Urgent pressure: the message may be trying to make you act quickly.")

    if any(re.search(pattern, lowered) for pattern in REWARD_PATTERNS):
        indicators.append("Unexpected reward or prize: verify the claim independently.")

    if any(re.search(pattern, lowered) for pattern in PAYMENT_PATTERNS):
        indicators.append("Payment instruction: verify the recipient and purpose before paying.")

    urls = _extract_urls(text)
    for url in urls:
        for warning in _url_warnings(url):
            indicators.append(f"Link warning ({url}): {warning}")

    # A transparent heuristic count, not a probability or verified fraud score.
    risk_score = min(100, len(indicators) * 20)
    if risk_score >= 60:
        risk_level = "High"
    elif risk_score >= 20:
        risk_level = "Caution"
    else:
        risk_level = "Low indicators detected"

    recommendations = [
        "Do not share OTPs, PINs, passwords, CVV, or full card details.",
        "Do not click a link or make a payment just because a message asks you to.",
        "Contact your bank using the official app, website typed manually, or the number on your card.",
    ]

    if urls:
        recommendations.insert(
            0,
            "Do not open the included link until you independently verify the domain with your bank.",
        )

    if not indicators:
        indicators.append("No common warning patterns were detected. This does not prove the message is safe.")

    return {
        "status": "Analysis complete",
        "risk_level": risk_level,
        "risk_score": risk_score,
        "indicators": indicators,
        "urls": urls,
        "recommendations": recommendations,
        "disclaimer": (
            "This is a basic rule-based educational check, not a fraud-detection guarantee. "
            "A message may still be fraudulent even when few or no warning signs are detected."
        ),
    }


if __name__ == "__main__":
    sample = (
        "URGENT! Your bank account will be blocked today. Share your OTP "
        "and verify immediately at http://secure-bank-example-login.com"
    )
    result = analyze_scam_message(sample)
    print("Risk level:", result["risk_level"])
    print("Risk score:", result["risk_score"])
    print("Indicators:")
    for item in result["indicators"]:
        print("-", item)
