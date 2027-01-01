from shared.models import EngineeringResult


def interpret_result(result: EngineeringResult) -> dict:
    \"\"\"Explain supplied result metadata without changing or recalculating result values.\"\"\"
    return {
        "result_id": result.result_id,
        "summary": (
            f"Result {result.result_id} is marked {result.status.value}. "
            f"Data classification: {result.data_classification.value}."
        ),
        "assumptions": list(result.assumptions),
        "warnings": list(result.warnings),
        "limits_comparison": "not_performed",
        "original_values_preserved": True,
        "verification_statement": (
            "This explanation is not independent engineering verification."
        ),
    }
