import re
from typing import Dict, Any, List

# Common cities/locations associated with fraud cases or general seed data
KNOWN_LOCATIONS = [
    "Jamtara", "Nuh", "Delhi", "Mumbai", "Bengaluru", "Kolkata", 
    "Hyderabad", "Pune", "Gurugram", "Noida", "Chennai", "Nigeria",
    "London", "New York", "San Francisco", "Dubai", "Singapore"
]

# Common fraud keyword mappings to generate AI summary
FRAUD_CATEGORIES = {
    "upi": "UPI Phishing / Fraudulent Request",
    "phishing": "Phishing Link / Credential Harvesting",
    "support": "Tech Support Impersonation Scam",
    "bank": "Bank Account Impersonation / Unauthorized Transfer",
    "crypto": "Cryptocurrency Investment Scam",
    "ransomware": "Ransomware / Extortion Threat",
    "identity": "Identity Theft / Impersonation",
    "lottery": "Lottery Scam / Advance Fee Fraud",
    "job": "Fake Job Offer / Task Scam"
}

def analyze_text(text: str) -> Dict[str, Any]:
    """
    Analyzes incident descriptions to extract entities, generate summaries, 
    assess threat levels, and provide system recommendations.
    """
    if not text:
        return {
            "extractedEntities": {
                "phoneNumbers": [],
                "emails": [],
                "bankAccounts": [],
                "upiIds": [],
                "ipAddresses": [],
                "geoLocations": []
            },
            "aiSummary": "No incident description provided for analysis.",
            "riskLevel": "Low",
            "recommendations": []
        }

    # Regex definitions
    # Phone numbers: matches standard international formats or 10-digit Indian/US numbers
    phone_pattern = r"\+?\b[1-9]\d{1,2}[-.\s]?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b|\b\d{10}\b"
    
    # Emails
    email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
    
    # Bank accounts (typically 9 to 18 digits)
    bank_pattern = r"\b\d{9,18}\b"
    
    # UPI IDs (e.g., username@bankname or username@upi)
    upi_pattern = r"\b[a-zA-Z0-9.\-_]+@[a-zA-Z]{3,}\b"
    
    # IPv4 addresses
    ip_pattern = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"

    # Extraction
    raw_phones = re.findall(phone_pattern, text)
    # Filter out potential bank accounts/IPs from phone regex matches
    phones = list(set([p for p in raw_phones if not p.replace("-", "").replace(".", "").replace(" ", "").isdigit() or len(p.strip()) == 10 or (p.startswith("+") and len(p.strip()) > 10)]))
    
    emails = list(set(re.findall(email_pattern, text)))
    
    # Filter out any phone numbers from bank account regex matches
    raw_banks = re.findall(bank_pattern, text)
    banks = list(set([b for b in raw_banks if b not in phones]))
    
    # Filter out emails that might get matched as UPIs by stripping email matches
    raw_upis = re.findall(upi_pattern, text)
    upis = list(set([u for u in raw_upis if u not in emails]))
    
    ips = list(set(re.findall(ip_pattern, text)))
    
    # Geo locations: match keywords from KNOWN_LOCATIONS in the text
    locations = []
    for loc in KNOWN_LOCATIONS:
        if re.search(r"\b" + re.escape(loc) + r"\b", text, re.IGNORECASE):
            locations.append(loc)
    locations = list(set(locations))

    # Determine risk level based on indicator counts
    indicator_count = len(phones) + len(emails) + len(banks) + len(upis) + len(ips)
    
    # Determine fraud category
    detected_cat = "General Fraud"
    for keyword, cat_name in FRAUD_CATEGORIES.items():
        if re.search(r"\b" + re.escape(keyword) + r"\b", text, re.IGNORECASE):
            detected_cat = cat_name
            break

    # Generate Dynamic AI Summary
    entities_found_str = []
    if phones: entities_found_str.append(f"Phone(s): {', '.join(phones)}")
    if banks: entities_found_str.append(f"Bank Account(s): {', '.join(banks)}")
    if upis: entities_found_str.append(f"UPI ID(s): {', '.join(upis)}")
    if ips: entities_found_str.append(f"IP Address(es): {', '.join(ips)}")
    
    entity_summary = " with indicators: " + "; ".join(entities_found_str) if entities_found_str else ""
    ai_summary = f"Detected potential {detected_cat}{entity_summary}. The perpetrator used social engineering tactics to extract funds/credentials."

    # Risk level thresholding
    if indicator_count >= 3 or "ransomware" in text.lower() or "critical" in text.lower():
        risk_level = "Critical"
    elif indicator_count == 2 or "bank" in text.lower() or "phishing" in text.lower():
        risk_level = "High"
    elif indicator_count == 1:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # Generate actionable Recommendations
    recommendations = []
    if banks:
        recommendations.append("Liaise with NPCI/intermediary bank to block transactions and freeze the suspect account.")
    if upis:
        recommendations.append("File a dispute with the UPI Payment Service Provider (PSP) to flag the suspect VPA (Virtual Payment Address).")
    if phones:
        recommendations.append("Submit the suspect phone number to regional telecom providers for SIM-card registration review.")
    if ips:
        recommendations.append("Geolocate the host IP, check VPN/Tor exit node databases, and alert the hosting ISP.")
    if emails:
        recommendations.append("Report the phishing email domain to the registrar and mail provider (e.g. Gmail Abuse).")
    
    # Default recommendations if list is short
    if not recommendations:
        recommendations.append("Monitor victim's bank statement for any subsequent unauthorized attempts.")
        recommendations.append("Advise the victim to update security credentials, enable MFA, and run a full antivirus scan.")
    else:
        recommendations.append("Advise the victim to report the incident on the national cyber crime portal.")
        
    return {
        "extractedEntities": {
            "phoneNumbers": phones,
            "emails": emails,
            "bankAccounts": banks,
            "upiIds": upis,
            "ipAddresses": ips,
            "geoLocations": locations
        },
        "aiSummary": ai_summary,
        "riskLevel": risk_level,
        "recommendations": recommendations
    }
