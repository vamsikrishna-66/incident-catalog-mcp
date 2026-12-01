# Incident Catalog MCP

Give an MCP client controlled, read-only access to a fictional incident catalog. The server exposes `list_incidents`, `get_incident`, and `summarize_incidents` through stdio. Tool calls log operation names and result counts or lookup status to stderr.

Requires Python 3.10+.

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python smoke.py
```

Set the client command to the absolute path of `.venv/bin/python` and its first argument to the absolute path of `server.py`. See `incidents.json` for the local data schema. The smoke script starts the MCP subprocess, negotiates the protocol, and checks tool discovery, filters, lookups, grouped counts, and invalid inputs.
