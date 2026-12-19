import hashlib
import os
import sqlite3
from datetime import datetime, timedelta, timezone

LIMA = timezone(timedelta(hours=-5))

def now():
    return datetime.now(LIMA).isoformat()

def digest(secret):
    return hashlib.sha256(secret.encode()).hexdigest()

def connect(path=None):
    db = sqlite3.connect(path or os.getenv("DATABASE_PATH", "addon.sqlite3"))
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS devices (
      id TEXT PRIMARY KEY, secret_hash TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
      label TEXT NOT NULL, status TEXT NOT NULL, created TEXT NOT NULL,
      user_id TEXT, role TEXT, queue_id TEXT);
    CREATE INDEX IF NOT EXISTS device_status ON devices(status);
    CREATE TABLE IF NOT EXISTS confirmations (
      snapshot TEXT PRIMARY KEY, device_id TEXT, ticket_id TEXT, data TEXT, expires TEXT);
    CREATE TABLE IF NOT EXISTS transfer_audit (
      reference TEXT PRIMARY KEY, created TEXT, device_id TEXT, user_id TEXT,
      phone TEXT, ticket_id TEXT, connection_id TEXT, old_owner TEXT, old_queue TEXT,
      target_owner TEXT, target_queue TEXT, result TEXT);
    CREATE INDEX IF NOT EXISTS audit_date ON transfer_audit(created);
    """)
    prune(db)
    return db

def prune(db):
    today = datetime.now(LIMA)
    try:
        cutoff = today.replace(year=today.year-1)
    except ValueError:
        cutoff = today.replace(year=today.year-1, day=28)
    db.execute("DELETE FROM transfer_audit WHERE created < ?", (cutoff.isoformat(),))
    db.execute("DELETE FROM confirmations WHERE expires < ?", (now(),))
    db.commit()
