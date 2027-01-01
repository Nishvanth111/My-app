# Deployment and zero-cost constraints

Local development is the guaranteed no-subscription baseline. Python, FastAPI, SQLite,
NumPy/SciPy, React, Vite and Three.js are available as free/open-source software subject
to their respective licences.

A hosted free tier is not guaranteed to remain free and may impose sleep, storage, bandwidth,
build or WebSocket restrictions. Verify current terms at deployment time. Do not assume a
Render free service provides persistent disks or all required WebSocket/runtime features.

Recommended initial deployment: local development with SQLite and local file storage.
For a hosted deployment, select a provider only after verifying free-tier limits, persistence,
WebSocket support, regional availability and whether a payment method is required.
If durable object storage is unavailable at zero cost, keep uploads local or clearly mark
hosted persistence as unavailable rather than silently using ephemeral disk.

Never place secrets in `VITE_` variables. Frontend variables are public.
