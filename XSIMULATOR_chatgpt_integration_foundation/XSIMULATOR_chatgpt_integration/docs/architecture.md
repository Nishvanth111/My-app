# Architecture baseline

```text
Claude frontend (not yet inspected)
        |
        | HTTP / WebSocket — contract pending reconciliation
        v
Gemini backend (not yet inspected)
        |
        +---- shared/       Pydantic contracts
        |
        +---- intelligence/
                 providers/       provider adapters
                 generation/      model-generation job lifecycle
                 interpretation/ documents and engineering results
                 validation/     schemas and units
                 integration/    subsystem consistency analysis
                 reports/        report assembly
```

The intelligence package is a library, not a second backend server. The eventual backend
should call it through a thin service layer. Do not duplicate project/file/simulation
persistence until Gemini's existing models and storage design have been reviewed.

Provider calls must be asynchronous, time-bounded, server-side and schema-validated.
Offline mode is the default and makes no claim to AI generation.
