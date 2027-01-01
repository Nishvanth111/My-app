from typing import Any
from app.models import Subsystem


def validate_subsystem_integration(subsystems: list[Subsystem], interface_info: dict[str, Any]) -> tuple[str, list[str]]:
    warnings: list[str] = []
    if len(subsystems) < 2:
        return "incomplete", ["At least two subsystems are required to validate an interface."]

    missing_specs = [s.name for s in subsystems if not s.interface_info]
    if missing_specs:
        warnings.append(f"Missing subsystem interface_info for: {', '.join(missing_specs)}")

    required_keys = {"protocol", "units", "coordinate_frame"}
    present_keys = set(interface_info.keys())
    missing_keys = sorted(required_keys - present_keys)
    if missing_keys:
        warnings.append(f"Incomplete integration interface specification; missing: {', '.join(missing_keys)}")

    if warnings:
        return "incomplete", warnings

    frames = {s.interface_info.get("coordinate_frame") for s in subsystems if s.interface_info.get("coordinate_frame")}
    if len(frames) > 1:
        warnings.append(f"Coordinate frame mismatch across subsystems: {sorted(frames)}")
        return "warning", warnings

    return "valid", []
