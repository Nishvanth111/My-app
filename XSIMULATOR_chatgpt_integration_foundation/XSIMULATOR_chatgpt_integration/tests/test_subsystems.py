from intelligence.integration.subsystems import compare_parameters, analyse_subsystem
from shared.models import Parameter, Subsystem


def test_parameter_unit_mismatch_is_reported():
    result = compare_parameters(
        [Parameter(name="pressure", value=10, unit="kPa")],
        [Parameter(name="pressure", value=10, unit="Pa")]
    )
    assert result["warnings"]
    assert result["compatibility"] == "undetermined"


def test_missing_coordinate_system_is_reported():
    subsystem = Subsystem(subsystem_id="s1", project_id="p1", name="Power")
    assert "Coordinate system is unspecified" in analyse_subsystem(subsystem)["warnings"]
