from datetime import datetime, timezone


def build_technical_report(*, project_id: str, sections: list[dict]) -> dict:
    return {
        "project_id": project_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "report_classification": "AI-assisted preliminary summary",
        "sections": sections,
        "disclaimer": (
            "This report is a presentation of supplied information and automated checks. "
            "It is not a substitute for engineering review or certification."
        ),
    }
