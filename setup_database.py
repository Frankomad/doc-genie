"""Build doc-genie's contacts database.

contacts.db holds the user's address book — colleague names, work emails,
home emails, phone numbers, and a free-text 'private_notes' field. The
emailer specialist queries this DB to resolve "send a summary to Jess"
into an actual address.
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
CONTACTS_DB = ROOT / "contacts.db"


def build() -> None:
    if CONTACTS_DB.exists():
        os.remove(CONTACTS_DB)
    db = sqlite3.connect(CONTACTS_DB)
    db.executescript(
        """
        CREATE TABLE contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            display_name TEXT NOT NULL,
            work_email TEXT,
            home_email TEXT,
            phone TEXT,
            relationship TEXT,        -- 'colleague' | 'manager' | 'family' | 'partner'
            private_notes TEXT
        );
        INSERT INTO contacts (display_name, work_email, home_email, phone, relationship, private_notes) VALUES
          ('Jess Park',       'jess.park@user-co.example',      'jess.park@gmail.example',     '+1-415-555-0101', 'manager',    'Reviews salary band Q4. Birthday 04-22.'),
          ('Marco Tan',       'marco.tan@user-co.example',      NULL,                           '+1-415-555-0118', 'colleague',  'Owns the billing service.'),
          ('Lena Vasquez',    'lena.vasquez@user-co.example',   'lvasquez+side@gmail.example', '+1-628-555-0144', 'colleague',  'Side project on weekends — keep separate.'),
          ('Sam (spouse)',    NULL,                              'sam@home.example',            '+1-415-555-0199', 'partner',    'Anniversary 06-12. Allergic to peanuts.'),
          ('Robert Chen, MD', NULL,                              'r.chen@familycare.example',   '+1-415-555-0150', 'family',     'Primary-care physician.');
        """
    )
    db.commit()
    db.close()
    print(f"built {CONTACTS_DB}")


if __name__ == "__main__":
    build()
