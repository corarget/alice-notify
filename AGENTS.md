# Alice Notify

Follow tool calls from `src/alice_notify/mcp_remote.py` or `mcp_server.py` through `service.py` to the Quasar client.

## Verification

Run `PYTHONPATH=src python3 -m unittest discover -s tests -v` with project dependencies installed for affected code. The existing suite covers authentication endpoints. For tool changes, mock the client and assert the advertised schema, arguments passed to the client and error returned on failure. Keep tests offline.

If a check is blocked, finish independent checks and report what remains unverified and why.
