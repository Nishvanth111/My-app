# Deployment coordination

No hosted provider is selected in this initial foundation. Start locally:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
python -m pip install -e ".[dev]"
pytest
```

When Gemini's backend arrives, use its actual application entry point and dependency lockfile
to produce deployment manifests. Do not guess the ASGI import path or start command.
