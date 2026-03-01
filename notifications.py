import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("n8nSender")

# Unified path to avoid conflict with existing workflows
N8N_OUTBOUND_WEBHOOK = "http://localhost:5678/webhook/outbound-msg-v2"

def send_message(channel, target, text):
    if not target or not text:
        return False
    clean_number = str(target).replace("+", "").replace(" ", "").strip()
    payload = {"target": clean_number, "text": text}
    try:
        response = requests.post(N8N_OUTBOUND_WEBHOOK, json=payload, timeout=10)
        if response.status_code == 200:
            logger.info(f"✅ Message sent to n8n for {clean_number}")
            return True
        return False
    except Exception as e:
        logger.error(f"❌ n8n link failed: {e}")
        return False

def send_to_user(mobile, text):
    return send_message("whatsapp", mobile, text)

def send_to_admins(admin_list, text):
    for adm in admin_list:
        wa = adm.get("whatsapp")
        if wa: send_message("whatsapp", wa, text)