from intelligence.generation.workflow import (
    ModelJobStatus, assess_model_request, attach_generation_result
)
from shared.models import ModelGenerationRequest, Dimension


def test_missing_dimensions_require_information():
    request = ModelGenerationRequest(
        project_id="p1", subsystem_id="s1", reference_description="A rectangular panel"
    )
    job = assess_model_request(request)
    assert job.status == ModelJobStatus.NEEDS_INFORMATION
    assert job.missing_information


def test_request_with_minimum_inputs_is_queued():
    request = ModelGenerationRequest(
        project_id="p1", subsystem_id="s1", reference_description="Panel",
        dimensions=[Dimension(name="length", value=1.2, unit="m")], units="m"
    )
    job = assess_model_request(request)
    assert job.status == ModelJobStatus.QUEUED


def test_result_format_is_checked():
    request = ModelGenerationRequest(project_id="p1", subsystem_id="s1")
    job = assess_model_request(request)
    try:
        attach_generation_result(job, model_uri="storage://model", model_format="step")
        assert False, "STEP must not be accepted without a CAD conversion pipeline"
    except ValueError:
        pass
