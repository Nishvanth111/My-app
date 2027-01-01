# XSIMULATOR — ChatGPT integration foundation

This package is the initial, provider-independent intelligence and integration foundation.
It is intentionally separate from Claude's frontend and Gemini's backend until their
actual source and API contracts are available.

## Scope
- Shared Pydantic contracts for projects, subsystems, files, simulations, telemetry and errors.
- Provider-neutral AI interfaces and a deterministic no-AI fallback.
- Preliminary model-generation job workflow (provider adapter is a plug-in point).
- Document extraction interface with an honest text-only baseline.
- Subsystem consistency checks and engineering-result interpretation.
- Unit tests and integration notes.

## Zero-cost operation
The foundation has no mandatory hosted AI provider, paid API, database or cloud service.
The fallback workflows run locally. Optional providers can be added later, subject to
their current terms and limits. No provider is configured by default.

## Requirements
- Python 3.11+
- Install: `python -m pip install -e ".[dev]"`
- Test: `pytest`

## Important status
This is a foundation, not a claim that the complete XSIMULATOR application is integrated.
The frontend/backend API paths must be reconciled against the real Claude and Gemini source.
Engineering checks are preliminary consistency checks, not certification or safety approval.
