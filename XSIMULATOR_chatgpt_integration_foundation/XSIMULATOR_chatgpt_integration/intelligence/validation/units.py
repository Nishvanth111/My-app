from dataclasses import dataclass


@dataclass(frozen=True)
class UnitDefinition:
    symbol: str
    dimension: str
    to_base: float


# Deliberately small, explicit starter registry. Extend only with reviewed definitions.
UNITS = {
    "m": UnitDefinition("m", "length", 1.0),
    "mm": UnitDefinition("mm", "length", 1e-3),
    "cm": UnitDefinition("cm", "length", 1e-2),
    "km": UnitDefinition("km", "length", 1e3),
    "kg": UnitDefinition("kg", "mass", 1.0),
    "g": UnitDefinition("g", "mass", 1e-3),
    "s": UnitDefinition("s", "time", 1.0),
    "min": UnitDefinition("min", "time", 60.0),
    "K": UnitDefinition("K", "temperature", 1.0),
    "Pa": UnitDefinition("Pa", "pressure", 1.0),
    "kPa": UnitDefinition("kPa", "pressure", 1e3),
    "MPa": UnitDefinition("MPa", "pressure", 1e6),
    "W": UnitDefinition("W", "power", 1.0),
    "kW": UnitDefinition("kW", "power", 1e3),
    "J": UnitDefinition("J", "energy", 1.0),
    "kJ": UnitDefinition("kJ", "energy", 1e3),
}


def convert_value(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in UNITS or to_unit not in UNITS:
        raise ValueError("Unknown unit; add it to the reviewed unit registry first")
    source, target = UNITS[from_unit], UNITS[to_unit]
    if source.dimension != target.dimension:
        raise ValueError(f"Incompatible dimensions: {source.dimension} and {target.dimension}")
    return value * source.to_base / target.to_base


def check_unit_consistency(items: list[dict]) -> list[str]:
    warnings: list[str] = []
    dimensions: dict[str, str] = {}
    for item in items:
        name, unit = item.get("name"), item.get("unit")
        if not name or not unit:
            warnings.append("Parameter is missing a name or unit")
        elif unit not in UNITS:
            warnings.append(f"{name}: unrecognised unit {unit!r}")
        else:
            dimensions[name] = UNITS[unit].dimension
    return warnings
