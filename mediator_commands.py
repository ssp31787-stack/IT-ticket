from models import (
    get_ticket_by_code,
    add_history,
    update_ticket_status,
    close_ticket,
)
from notifications import send_to_user

def handle_admin_whatsapp_message(from_number, text):
    parts = text.strip().split(" ", 1)
    if len(parts) < 2: return 
    
    raw_code = parts[0].upper()
    cmd_text = parts[1].strip()
    
    ticket_code = f"TKT{raw_code.zfill(5)}" if raw_code.isdigit() else raw_code
    ticket = get_ticket_by_code(ticket_code)
    if not ticket: return

    t_id = ticket["id"]
    u_mob = ticket["user_mobile"]
    u_name = ticket["name"]
    cmd_up = cmd_text.upper()

    if cmd_up == "OK":
        close_ticket(t_id, f"WA Admin {from_number}")
        add_history(t_id, "Admin WA", cmd_text, "Resolved")
        send_to_user(u_mob, f"Dear {u_name}, Ticket {ticket_code} is Resolved.")
    elif cmd_up == "L3":
        update_ticket_status(t_id, "Escalated")
        add_history(t_id, "Admin WA", cmd_text, "Escalated")
        send_to_user(u_mob, f"Dear {u_name}, Ticket {ticket_code} is Escalated.")
    elif cmd_up == "RS":
        add_history(t_id, "Admin WA", cmd_text, "Restart PC")
        send_to_user(u_mob, f"Dear {u_name}, please restart your PC for ticket {ticket_code}.")
    elif cmd_up == "AD":
        add_history(t_id, "Admin WA", cmd_text, "AnyDesk")
        send_to_user(u_mob, f"Dear {u_name}, share your AnyDesk ID for ticket {ticket_code}.")
    else:
        add_history(t_id, "Admin WA", cmd_text, "Update")
        send_to_user(u_mob, f"IT Admin Update for {ticket_code}: {cmd_text}")