# Integration guide

1. Obtain the actual Claude frontend and Gemini backend source trees.
2. Inventory manifests, Python versions, routes, DTOs, database models, storage and tests.
3. Compare actual contracts with `shared/models.py`; revise only after agreement.
4. Add an adapter in Gemini's backend that calls `intelligence` services.
5. Keep all provider credentials in backend environment variables.
6. Configure frontend only with public `VITE_API_BASE_URL` and `VITE_WS_BASE_URL`.
7. Add contract tests against the actual backend TestClient and frontend API client.
8. Run unit, integration and end-to-end suites; record commands and results.

Do not report integration complete until the real frontend and backend have been exercised
together. This archive contains no Claude or Gemini source and therefore cannot prove that.
