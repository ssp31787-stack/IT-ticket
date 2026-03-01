import json, threading
from models import (
    create_ticket,
    update_ticket_status,
    close_ticket,
    get_ticket_by_code,
    add_history,
)
from notifications import send_to_user, send_to_admins
from mediator_commands import handle_admin_whatsapp_message
from ai_helper import analyze_ticket

def load_config():
    with open("config.json", "r", encoding="utf-8-sig") as f:
        return json.load(f)

def process_admin_command(channel, sender, text):
    cfg = load_config()
    sender_clean = sender.replace("+","").strip()
    admin_was = [a["whatsapp"].replace("+","").strip() for a in cfg.get("admins", [])]
    if sender_clean in admin_was:
        handle_admin_whatsapp_message(sender, text)

def createnewticket(name, mobile, project, office, description):
    t_id, code = create_ticket(name, mobile, project, office, description)
    tkt = get_ticket_by_code(code)
    
    # Notify User
    send_to_user(mobile, f"Dear {name}, Ticket {code} registered.")
    
    # Notify Admins
    cfg = load_config()
    site_admins = [a for a in cfg["admins"] if office in a["sites"]]
    msg = f"New Ticket {code}\nSite: {office}\nUser: {name}\nIssue: {description}\nReply: {code} OK/L3/[text]"
    send_to_admins(site_admins or cfg["admins"], msg)
    
    # AI Analysis background thread
    threading.Thread(target=lambda: add_history(t_id, "AI", analyze_ticket(description), "AI Analysis")).start()
    return t_id, code

def updateticketstatus(t_id, code, status, actor):
    if status == "Resolved": close_ticket(t_id, actor)
    else: update_ticket_status(t_id, status)
    add_history(t_id, actor, f"Status updated to {status} by {actor}", status)

def notifyuser(ticket_code, mode, custom_message=""):
    ticket = get_ticket_by_code(ticket_code)
    if not ticket: return
    text = custom_message.strip() if mode == "custom" else f"Ticket {ticket_code} status updated."
    send_to_user(ticket["user_mobile"], text)
    add_history(ticket["id"], "Portal Admin", text, "Custom")