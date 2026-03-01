import os, json, io
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
import openpyxl
from ticketlogic import (
    createnewticket, updateticketstatus, notifyuser,
    process_admin_command, load_config
)
from models import (
    get_all_tickets, get_ticket_history, init_db,
    get_ticket_by_code, add_history
)

app = Flask(__name__)
app.secret_key = "cpeccitticketingsecret2026"

ADMINUSER = "Admin"
ADMINPASS = "Allied@2020"

init_db()

@app.route("/")
def index():
    return render_template("index.html", offices=load_config().get("allowed_offices", []))

@app.route("/submit", methods=["POST"])
def submitticket():
    try:
        createnewticket(
            request.form.get("name"),
            request.form.get("mobile"),
            request.form.get("project"),
            request.form.get("office"),
            request.form.get("description"),
        )
        flash("✅ Ticket created! Confirmation sent via WhatsApp.", "success")
        return redirect(url_for("index"))
    except Exception as e:
        flash(f"Error: {str(e)}", "error")
        return redirect(url_for("index"))

@app.route("/webhook", methods=["POST"])
def n8n_webhook():
    """Receives admin replies from n8n."""
    try:
        data = request.json or {}
        sender = data.get("sender")
        text = data.get("text")
        if sender and text:
            process_admin_command("whatsapp", sender, text)
            return jsonify({"status": "success"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "ignored"}), 200

@app.route("/adminlogin", methods=["GET", "POST"])
def adminlogin():
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "").strip()
        if u == ADMINUSER and p == ADMINPASS:
            session["adminlogged"] = True
            return redirect(url_for("admindashboard"))
        flash("Invalid credentials", "error")
    return render_template("adminlogin.html")

@app.route("/adminlogout")
def adminlogout():
    session.pop("adminlogged", None)
    return redirect(url_for("adminlogin"))

@app.route("/admindashboard")
def admindashboard():
    if not session.get("adminlogged"): return redirect(url_for("adminlogin"))
    tkts = get_all_tickets()
    stats = {
        "total": len(tkts),
        "open": len([t for t in tkts if t["status"] == "Open"]),
        "resolved": len([t for t in tkts if t["status"] == "Resolved"]),
        "escalated": len([t for t in tkts if t["status"] == "Escalated"]),
    }
    return render_template("admindashboard.html", tickets=tkts, stats=stats)

@app.route("/admin/ticket/<ticketcode>")
def adminticketdetail(ticketcode):
    if not session.get("adminlogged"): return redirect(url_for("adminlogin"))
    tkt = get_ticket_by_code(ticketcode)
    if not tkt: return redirect(url_for("admindashboard"))
    history = get_ticket_history(tkt["id"])
    return render_template("ticketdetail.html", ticket=tkt, history=history)

@app.route("/admin/ticket/<ticketcode>/action", methods=["POST"])
def ticketaction(ticketcode):
    if not session.get("adminlogged"): return redirect(url_for("adminlogin"))
    tkt = get_ticket_by_code(ticketcode)
    if not tkt: return redirect(url_for("admindashboard"))
    action = request.form.get("action")
    if action == "resolve":
        updateticketstatus(tkt["id"], ticketcode, "Resolved", "Portal Admin")
        flash(f"✅ Ticket {ticketcode} Resolved.", "success")
    elif action == "escalate":
        updateticketstatus(tkt["id"], ticketcode, "Escalated", "Portal Admin")
        flash(f"⚠️ Ticket {ticketcode} Escalated.", "success")
    elif action == "send_message":
        notifyuser(ticketcode, "custom", request.form.get("custom_message"))
        flash("📩 Custom Status Update sent.", "success")
    return redirect(url_for("adminticketdetail", ticketcode=ticketcode))

@app.route("/adminreport")
def generatereport():
    if not session.get("adminlogged"): return redirect(url_for("adminlogin"))
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Ticket", "Status", "Date", "User", "Mobile", "Office"])
    for t in get_all_tickets():
        ws.append([t["code"], t["status"], t["created_at"], t["name"], t["user_mobile"], t["office"]])
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return send_file(output, mimetype="application/xlsx", as_attachment=True, download_name="IT_Report.xlsx")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8100, debug=True)