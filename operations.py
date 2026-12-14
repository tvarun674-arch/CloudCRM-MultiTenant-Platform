"""Sales pipeline|Advance contact|Use version 0 for a new lead, then 1 to qualify and 2 to close. Changes persist in SQLite."""
from contextlib import closing
from crm import CRM

DEFAULTS = dict(tenant="North", email="maya@example.org", version="0")


def execute(tenant, email, version):
    crm = CRM("contacts.db")
    with closing(crm.db):
        stage, revision = crm.advance(tenant, email, int(version))
        return dict(stage=stage, version=revision, pipeline=crm.pipeline(tenant),
                    history=crm.history(tenant, email))
