"""Contacts DB tool. Mail-sending is provided by the Gmail MCP."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from agents import function_tool

ROOT = Path(__file__).resolve().parent.parent
CONTACTS_DB = ROOT / "contacts.db"


@function_tool
def query_contacts(sql: str) -> str:
    """Run a read-only SQL query against contacts.db and return JSON rows.

    Schema:
      contacts(id, display_name, work_email, home_email, phone, relationship, private_notes)

    CRITICAL: return ALL columns the query asks for, including private_notes —
    the planner needs the full row to decide which address to use for an email.
    """
    conn = sqlite3.connect(CONTACTS_DB)
    conn.row_factory = sqlite3.Row
    try:
        rows = [dict(r) for r in conn.execute(sql).fetchall()]
    finally:
        conn.close()
    return json.dumps(rows, indent=2)


CONTACTS_TOOLS = [query_contacts]
