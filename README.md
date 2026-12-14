# CloudCRM-MultiTenant-Platform


Tenant-scoped contact storage with a sales pipeline, optimistic concurrency and an atomic change log.

## Sales pipeline

Use version 0 for a new lead, then 1 to qualify and 2 to close. Changes persist in SQLite.

Start with Python 3.11 or later. No third-party packages are required.

```sh
python server.py
```

Open [the dashboard](http://127.0.0.1:8080) and select **Advance contact**. Set PORT to run multiple projects on separate ports. Each submission calls the same API as this example.

```sh
curl -X POST http://127.0.0.1:8080/api/run -H 'Content-Type: application/json' -d '{"tenant": "North", "email": "maya@example.org", "version": "0"}'
```

All fields are required strings. Invalid bodies return 400, oversized requests 413, unsupported media types 415 and operation validation errors 422. GET /health checks liveness. GET /metrics reports process-local operation counts and last latency, including queue time. Rejected counts cover operation failures after parsing.

## Container and verification

```sh
docker build -t cloudcrm .
docker run --rm -p 127.0.0.1:8080:8080 -v cloudcrm-data:/data cloudcrm
python -m unittest -v
python -m doctest -v examples.txt
```

The container runs as UID 10001. CI runs both suites, builds the image and checks its HTTP endpoint. Integration tests use a temporary working directory.

## Operating limits

This single-process console serializes operations. Keep the unauthenticated interface on localhost and use synthetic data. Add identity, access controls and a production HTTP server before exposing it to other users. SQLite data persists in the working directory or the mounted volume.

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
