# CloudCRM-MultiTenant-Platform


Tenant-scoped contact storage with a sales pipeline, optimistic concurrency and an atomic change log.

## Run the examples and tests

Python 3.11+ with the standard library. From the repository root run

```sh
python -m doctest -v examples.txt
```

## Example session

```pycon
>>> from crm import *
>>> c = CRM()
>>> c.advance("east", "A@example.org", 0)
('lead', 1)
>>> c.pipeline("west")
{}
>>> c.advance("east", "a@example.org", 1)
('qualified', 2)
>>> c.advance("east", "a@example.org", 1)
Traceback (most recent call last):
...
ValueError: Version conflict
>>> c.history("east", "a@example.org")
[('lead', 1), ('qualified', 2)]
>>> c.pipeline("east")
{'qualified': 1}
```

## Design and limits

The tenant argument must come from a trusted application. Authentication and authorization belong at that boundary. SQLite serializes writers.

This standalone engineering demo runs without a Salesforce org.
