# API contract reconciliation — provisional

The following routes are proposals from the project brief, not verified routes:

- `GET /api/v1/health`
- `POST /api/v1/projects`, `GET /api/v1/projects`
- `POST /api/v1/subsystems`, `GET /api/v1/subsystems`
- `POST /api/v1/files/upload`
- `POST /api/v1/simulations`
- `GET /api/v1/simulations/{simulation_id}`
- `GET /api/v1/simulations/{simulation_id}/results`
- `POST /api/v1/calculations`
- `GET /api/v1/telemetry/status`
- `WS /api/v1/ws/telemetry`

Before implementation, compare these with Gemini's actual router definitions, request/response
schemas, authentication, persistence and error handling. Preserve existing working routes
unless a tested compatibility issue requires a change.

Recommended error envelope:
`{ "code": "VALIDATION_ERROR", "message": "...", "request_id": "...", "details": {} }`

All timestamps should be timezone-aware ISO 8601 UTC. IDs should be opaque strings.
