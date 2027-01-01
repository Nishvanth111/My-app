from intelligence.interpretation.documents import interpret_plain_text
from intelligence.interpretation.engineering import interpret_result
from shared.models import EngineeringResult, SimulationStatus, DataClassification


def test_document_baseline_does_not_invent_facts():
    result = interpret_plain_text(text="Tank pressure: 120 kPa", source_file_id="f1")
    assert result.facts == []
    assert result.status == "needs_review"
    assert "120 kPa" in result.summary


def test_engineering_interpretation_preserves_values():
    result = EngineeringResult(
        result_id="r1", simulation_id="sim1", status=SimulationStatus.COMPLETED,
        data_classification=DataClassification.SIMULATED, values={"pressure": 120},
        units={"pressure": "kPa"}
    )
    explanation = interpret_result(result)
    assert explanation["original_values_preserved"] is True
    assert explanation["limits_comparison"] == "not_performed"
