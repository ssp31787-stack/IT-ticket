import sqlite3
from datetime import datetime

DB_PATH = "tickets.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE,
            name TEXT,
            user_mobile TEXT,
            project TEXT,
            office TEXT,
            description TEXT,
            status TEXT DEFAULT 'Open',
            admin_wa TEXT,
            created_at TEXT,
            resolved_at TEXT,
            resolved_by TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER,
            sender TEXT,
            message TEXT,
            action_type TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

def create_ticket(name, user_mobile, project, office, description, admin_wa=""):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    created_at = datetime.now().isoformat()
    c.execute("""
        INSERT INTO tickets (name, user_mobile, project, office, description, status, admin_wa, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, user_mobile, project, office, description, "Open", admin_wa, created_at))
    ticket_id = c.lastrowid
    code = f"TKT{ticket_id:05d}"
    c.execute("UPDATE tickets SET code = ? WHERE id = ?", (code, ticket_id))
    conn.commit()
    conn.close()
    return ticket_id, code

def get_ticket_by_code(code):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    res = conn.execute("SELECT * FROM tickets WHERE code = ?", (code,)).fetchone()
    conn.close()
    return dict(res) if res else None

def get_all_tickets():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_history(ticket_id, sender, message, action_type):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT INTO history (ticket_id, sender, message, action_type, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (ticket_id, sender, message, action_type, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def update_ticket_status(ticket_id, status):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE tickets SET status = ? WHERE id = ?", (status, ticket_id))
    conn.commit()
    conn.close()

def close_ticket(ticket_id, resolved_by, status="Resolved"):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        UPDATE tickets
        SET status = ?, resolved_at = ?, resolved_by = ?
        WHERE id = ?
    """, (status, datetime.now().isoformat(), resolved_by, ticket_id))
    conn.commit()
    conn.close()

def get_ticket_history(ticket_id):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM history WHERE ticket_id = ? ORDER BY timestamp DESC",
        (ticket_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]