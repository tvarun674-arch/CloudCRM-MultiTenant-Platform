"""Tenant-scoped contact storage with a sales pipeline, optimistic concurrency and an atomic change log."""

import sqlite3


class CRM:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS contacts(
                tenant TEXT, email TEXT, stage TEXT, version INTEGER,
                PRIMARY KEY(tenant,email));
            CREATE TABLE IF NOT EXISTS history(
                tenant TEXT, email TEXT, stage TEXT, version INTEGER);
        """)

    def advance(self, tenant, email, expected):
        email = email.strip().lower()
        if not tenant.strip() or "@" not in email:
            raise ValueError("Invalid tenant or email")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute(
                "SELECT version FROM contacts WHERE tenant=? AND email=?",
                (tenant, email)).fetchone()
            version = row[0] if row else 0
            if expected != version:
                raise ValueError("Version conflict")
            if version == 3:
                raise ValueError("Already won")
            stage = ("lead", "qualified", "won")[version]
            values = (tenant, email, stage, version + 1)
            self.db.execute("REPLACE INTO contacts VALUES(?,?,?,?)", values)
            self.db.execute("INSERT INTO history VALUES(?,?,?,?)", values)
            return stage, version + 1

    def pipeline(self, tenant):
        return dict(self.db.execute(
            "SELECT stage,count(*) FROM contacts WHERE tenant=? GROUP BY stage",
            (tenant,)))

    def history(self, tenant, email):
        return self.db.execute(
            "SELECT stage,version FROM history WHERE tenant=? AND email=? ORDER BY version",
            (tenant, email.strip().lower())).fetchall()
