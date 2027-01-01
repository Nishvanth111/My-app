from shared.models import Subsystem, Parameter


def compare_parameters(left: list[Parameter], right: list[Parameter]) -> dict:
    \"\"\"Compare shared parameter names and units; never infer full subsystem compatibility.\"\"\"
    right_by_name = {item.name: item for item in right}
    matches, warnings = [], []
    for item in left:
        other = right_by_name.get(item.name)
        if other is None:
            continue
        if item.unit != other.unit:
            warnings.append(
                f"{item.name}: unit mismatch ({item.unit!r} vs {other.unit!r})"
            )
        else:
            matches.append(item.name)
    return {
        "matching_parameters": matches,
        "warnings": warnings,
        "compatibility": "undetermined",
        "reason": "Parameter-name comparison alone cannot establish interface compatibility.",
    }


def analyse_subsystem(subsystem: Subsystem) -> dict:
    warnings: list[str] = []
    for parameter in subsystem.parameters:
        if not parameter.unit:
            warnings.append(f"{parameter.name}: missing unit")
    if not subsystem.coordinate_system:
        warnings.append("Coordinate system is unspecified")
    return {
        "subsystem_id": subsystem.subsystem_id,
        "parameter_count": len(subsystem.parameters),
        "dependencies": subsystem.dependencies,
        "warnings": warnings,
        "compatibility": "not_assessed",
    }
