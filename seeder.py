from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from backend.models.models import Complaint, Alert, NetworkNode, NetworkEdge, Settings

# Helper templates for complaint descriptions
FRAUD_DETAILS = [
    {
        "type": "UPI Phishing",
        "desc": "Victim received a text message requesting urgent utility bill payment via a link. Upon clicking, a UPI collect request from suspect VPA '{upi}' was approved, debiting funds.",
        "severity": "High"
    },
    {
        "type": "Bank Fraud",
        "desc": "Victim was contacted by a caller impersonating a bank customer service representative. Caller claimed security verification was required and obtained OTP, transferring funds into bank account '{bank}'.",
        "severity": "Critical"
    },
    {
        "type": "Tech Support Scam",
        "desc": "Victim's computer displayed a mock virus alert screen instructing them to contact support at '{phone}'. The remote technician installed screen sharing software and accessed banking login.",
        "severity": "Medium"
    },
    {
        "type": "Phishing Link",
        "desc": "Victim clicked a promotional offer email sent from '{email}'. The site cloned a shopping gateway, stealing credit card details and initiating transactions from IP '{ip}'.",
        "severity": "High"
    },
    {
        "type": "Identity Theft",
        "desc": "Victim found that an unknown actor opened multiple retail accounts in their name using forged papers. Suspect logged in from IP '{ip}' and used phone '{phone}'.",
        "severity": "Medium"
    },
    {
        "type": "Ransomware",
        "desc": "Victim's company server was encrypted. Ransom note demanded Bitcoin. Incident trace shows initial access from IP '{ip}' linked to malicious email '{email}'.",
        "severity": "Critical"
    },
    {
        "type": "Job Scam",
        "desc": "Victim was recruited on Telegram for a part-time job ranking products. Instructed to deposit funds to unlock rewards. Transferred cash to bank account '{bank}' and UPI '{upi}'.",
        "severity": "High"
    }
]

NAMES = [
    "Aarav Sharma", "Priya Patel", "Aditya Reddy", "Neha Gupta", "Rahul Verma",
    "Sarah Jenkins", "Michael Chang", "Rajesh Kumar", "Sneha Rao", "John Doe",
    "Ananya Mishra", "Vikram Singh", "Deepika Padukone", "Siddharth Malhotra", "Karan Johar",
    "Emma Watson", "David Miller", "Chris Evans", "Jessica Taylor", "Daniel Craig",
    "Rohan Joshi", "Tanmay Bhat", "Zakir Khan", "Kanan Gill", "Biswa Kalyan",
    "Abhishek Upmanyu", "Nidhi Singh", "Mithila Palkar", "Sumeet Vyas", "Jitendra Kumar",
    "Shreya Ghoshal", "Arijit Singh", "Sonu Nigam", "Sunidhi Chauhan", "Shaan",
    "Virat Kohli", "Rohit Sharma", "Hardik Pandya", "Jasprit Bumrah", "Rishabh Pant",
    "Mary Kom", "P.V. Sindhu", "Sania Mirza", "Abhinav Bindra", "Neeraj Chopra",
    "Elon Musk", "Jeff Bezos", "Bill Gates", "Mark Zuckerberg", "Warren Buffett"
]

CITIES = ["Mumbai", "Bengaluru", "Delhi", "Gurugram", "Jamtara", "Noida", "Pune", "Hyderabad", "Nuh", "Kolkata", "Chennai"]

def seed_database(db: Session):


    # Don't seed again if data already exists
    if db.query(NetworkNode).count() > 0:
        return
    # 1. Verify if database is already seeded


    # Base pools of suspect details (to force overlaps and correlations)
    shared_phones = ["+919988776655", "+919876543210", "+919123456789", "+15550199283"]
    shared_banks = ["918273645271", "882736412349", "771234567890", "110022993388"]
    shared_upis = ["paytm.mule@okaxis", "refund.help@ybl", "crypto.buy@okicici", "gift.bonus@paytm"]
    shared_emails = ["support.verify@gmail-secure.com", "admin.update@security-alerts.net", "mule.trans@yandex.com"]
    shared_ips = ["103.14.24.5", "192.168.4.12", "45.12.33.22", "110.22.44.88", "185.220.101.5"]

    # 3. Seed Settings
    if db.query(Settings).count() == 0:
        settings = Settings(
            id=1,
            apiKeys='{"openai": "sk-proj-****************", "virus_total": "vt-key-**********"}',
            riskThreshold=75,
            enableNotifications=True,
            scanInterval=60
        )
        db.add(settings)

    # 4. Seed 20 Criminal Network Nodes (interconnected suspect web)
    # Total nodes = 20
    nodes_data = [
        # Suspects (4)
        {"id": "susp_jamtara_op", "label": "Jamtara syndicate lead", "type": "suspect", "riskScore": 95},
        {"id": "susp_mule_b", "label": "Money Mule Coordinator", "type": "suspect", "riskScore": 88},
        {"id": "susp_call_c", "label": "Phishing Call Center", "type": "suspect", "riskScore": 90},
        {"id": "susp_bot_d", "label": "Botnet Hostmaster", "type": "suspect", "riskScore": 92},
        
        # Phone numbers (4)
        {"id": "phone_+919988776655", "label": "+91 99887 76655", "type": "phone", "riskScore": 85},
        {"id": "phone_+919876543210", "label": "+91 98765 43210", "type": "phone", "riskScore": 75},
        {"id": "phone_+919123456789", "label": "+91 91234 56789", "type": "phone", "riskScore": 80},
        {"id": "phone_+15550199283", "label": "+1 555-019-9283", "type": "phone", "riskScore": 60},

        # UPI IDs (3)
        {"id": "upi_paytm.mule@okaxis", "label": "paytm.mule@okaxis", "type": "upi", "riskScore": 85},
        {"id": "upi_refund.help@ybl", "label": "refund.help@ybl", "type": "upi", "riskScore": 78},
        {"id": "upi_crypto.buy@okicici", "label": "crypto.buy@okicici", "type": "upi", "riskScore": 90},

        # Bank accounts (3)
        {"id": "bank_918273645271", "label": "A/C 918273645271", "type": "bank_account", "riskScore": 87},
        {"id": "bank_882736412349", "label": "A/C 882736412349", "type": "bank_account", "riskScore": 82},
        {"id": "bank_771234567890", "label": "A/C 771234567890", "type": "bank_account", "riskScore": 89},

        # IP addresses (3)
        {"id": "ip_103.14.24.5", "label": "103.14.24.5 (Proxy)", "type": "ip", "riskScore": 92},
        {"id": "ip_192.168.4.12", "label": "192.168.4.12 (LAN)", "type": "ip", "riskScore": 40},
        {"id": "ip_185.220.101.5", "label": "185.220.101.5 (Tor)", "type": "ip", "riskScore": 95},

        # Emails (3)
        {"id": "email_support.verify@gmail-secure.com", "label": "support.verify@gmail-secure.com", "type": "email", "riskScore": 89},
        {"id": "email_admin.update@security-alerts.net", "label": "admin.update@security-alerts.net", "type": "email", "riskScore": 84},
        {"id": "email_mule.trans@yandex.com", "label": "mule.trans@yandex.com", "type": "email", "riskScore": 80}
    ]

    for n in nodes_data:
        node = NetworkNode(id=n["id"], label=n["label"], type=n["type"], riskScore=n["riskScore"])
        db.add(node)
    db.flush()

    # Seed Edges connecting these nodes (showing a crime ring network)
    edges_data = [
        # Jamtara network links
        {"source": "susp_jamtara_op", "target": "phone_+919988776655", "label": "registered_sim"},
        {"source": "phone_+919988776655", "target": "upi_paytm.mule@okaxis", "label": "bound_to_vpa"},
        {"source": "upi_paytm.mule@okaxis", "target": "bank_918273645271", "label": "links_to_bank"},
        {"source": "bank_918273645271", "target": "susp_mule_b", "label": "owned_by_mule"},

        # Call center network links
        {"source": "susp_call_c", "target": "phone_+919876543210", "label": "spoofs_number"},
        {"source": "phone_+919876543210", "target": "upi_refund.help@ybl", "label": "advertises_vpa"},
        {"source": "upi_refund.help@ybl", "target": "bank_882736412349", "label": "links_to_bank"},
        {"source": "bank_882736412349", "target": "susp_mule_b", "label": "owned_by_mule"},

        # Botnet network links
        {"source": "susp_bot_d", "target": "ip_103.14.24.5", "label": "controls_ip"},
        {"source": "ip_103.14.24.5", "target": "email_support.verify@gmail-secure.com", "label": "hosts_mail_mx"},
        {"source": "email_support.verify@gmail-secure.com", "target": "upi_crypto.buy@okicici", "label": "authorizes_wallet"},
        {"source": "upi_crypto.buy@okicici", "target": "bank_771234567890", "label": "links_to_bank"},
        {"source": "bank_771234567890", "target": "susp_mule_b", "label": "owned_by_mule"},

        # Cross connections / shared attributes
        {"source": "susp_jamtara_op", "target": "ip_185.220.101.5", "label": "routes_via_tor"},
        {"source": "ip_185.220.101.5", "target": "email_mule.trans@yandex.com", "label": "sends_credentials"},
        {"source": "email_mule.trans@yandex.com", "target": "bank_918273645271", "label": "receives_tx_ledger"},
        {"source": "phone_+919123456789", "target": "email_admin.update@security-alerts.net", "label": "recovery_contact"},
        {"source": "email_admin.update@security-alerts.net", "target": "ip_192.168.4.12", "label": "logged_login"},
        {"source": "phone_+15550199283", "target": "susp_call_c", "label": "voip_routing"}
    ]

    for e in edges_data:
        edge = NetworkEdge(source=e["source"], target=e["target"], label=e["label"])
        db.add(edge)

    # 5. Seed 10 Alerts
    alert_templates = [
        {"title": "High Risk Correlation", "msg": "UPI ID 'paytm.mule@okaxis' was identified across 5 independent phishing complaints.", "sev": "Critical", "cat": "Correlation"},
        {"title": "Tor Node Access Detected", "msg": "Connection from Tor exit node IP '185.220.101.5' logged while creating new complaints.", "sev": "High", "cat": "Network"},
        {"title": "Bank Account Multiple Matches", "msg": "A/C '918273645271' identified in 3 active identity theft investigations.", "sev": "Critical", "cat": "Correlation"},
        {"title": "Phishing Campaign Spurt", "msg": "Sudden surge in complaints referencing the 'Job Offer product rating' keyword. 4 cases in last 24 hours.", "sev": "High", "cat": "Critical"},
        {"title": "VoIP Number Flagged", "msg": "Number '+1 555-019-9283' flagged by carrier firewall for high scam volume.", "sev": "Medium", "cat": "Network"},
        {"title": "New High Severity Fraud", "msg": "High-loss ransomware claim filed by victim against malicious payload linked to 'admin.update@security-alerts.net'.", "sev": "Critical", "cat": "Critical"},
        {"title": "Call Center Syndicate Activity", "msg": "Co-occurrence of support scam complaints pointing to '+91 98765 43210'.", "sev": "High", "cat": "Correlation"},
        {"title": "Subnet Block Alert", "msg": "IP Range '103.14.24.X' flagged by local ISP for hosting phishing endpoints.", "sev": "Medium", "cat": "Network"},
        {"title": "Mule Wallet Alert", "msg": "Multiple transaction payouts routed to flagged bank account '771234567890'.", "sev": "High", "cat": "Correlation"},
        {"title": "Simultaneous GEO Activity", "msg": "Logins from two different locations ('Mumbai' and 'London') detected for standard account trace within 30 minutes.", "sev": "Medium", "cat": "Network"}
    ]

    for idx, template in enumerate(alert_templates, start=1):
        alert = Alert(
            alertId=f"ALT-{idx:03d}",
            title=template["title"],
            message=template["msg"],
            severity=template["sev"],
            timestamp=datetime.now() - timedelta(days=random.randint(0, 5), hours=random.randint(1, 23)),
            status="Unread",
            category=template["cat"]
        )
        db.add(alert)

    db.commit()
