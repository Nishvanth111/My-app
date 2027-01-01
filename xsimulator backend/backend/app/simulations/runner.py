from datetime import datetime, timezone
from typing import Any
import numpy as np
from scipy.integrate import solve_ivp

from app.calculations.engine import MU_EARTH, R_EARTH, STEFAN_BOLTZMANN


def execute_simulation(simulation_type: str, model_tier: str, configuration: dict[str, Any]) -> dict[str, Any]:
    if simulation_type == "thermal_balance":
        required = {"heat_capacity_j_per_k", "area_m2", "emissivity", "initial_temp_k", "duration_s"}
        missing = sorted(required - set(configuration.keys()))
        if missing:
            raise ValueError(f"Missing required thermal boundary/material parameters: {missing}")

        c_th = float(configuration["heat_capacity_j_per_k"])
        area = float(configuration["area_m2"])
        eps = float(configuration["emissivity"])
        t0 = float(configuration["initial_temp_k"])
        duration = float(configuration["duration_s"])
        q_abs = float(configuration.get("q_absorbed_w", 0.0))
        steps = int(configuration.get("steps", 50))

        def rhs(_t, y):
            t_curr = float(y[0])
            return [(q_abs - eps * STEFAN_BOLTZMANN * area * (t_curr**4)) / c_th]

        t_eval = np.linspace(0.0, duration, max(2, steps))
        sol = solve_ivp(rhs, (0.0, duration), [t0], t_eval=t_eval, method="RK45")
        return {
            "model_tier": model_tier,
            "solver": "scipy.integrate.solve_ivp(RK45)",
            "time_s": sol.t.tolist(),
            "temperature_k": sol.y[0].tolist(),
            "final_temperature_k": float(sol.y[0][-1]),
        }

    if simulation_type == "orbital_two_body":
        r0 = float(configuration.get("radius_m", R_EARTH + 400_000.0))
        v0 = float(configuration.get("velocity_mps", (MU_EARTH / r0) ** 0.5))
        duration = float(configuration.get("duration_s", 5400.0))
        steps = int(configuration.get("steps", 100))

        def rhs(_t, state):
            x, y, vx, vy = state
            r = (x * x + y * y) ** 0.5
            factor = -MU_EARTH / (r**3)
            return [vx, vy, factor * x, factor * y]

        t_eval = np.linspace(0.0, duration, max(2, steps))
        sol = solve_ivp(rhs, (0.0, duration), [r0, 0.0, 0.0, v0], t_eval=t_eval, method="RK45")
        return {
            "model_tier": model_tier,
            "solver": "scipy.integrate.solve_ivp(RK45)",
            "time_s": sol.t.tolist(),
            "x_m": sol.y[0].tolist(),
            "y_m": sol.y[1].tolist(),
        }

    raise ValueError(f"Unsupported simulation_type: {simulation_type}")


def transition_simulation_status(current: str, action: str) -> str:
    transitions = {
        ("running", "pause"): "paused",
        ("paused", "resume"): "running",
        ("running", "stop"): "stopped",
        ("paused", "stop"): "stopped",
    }
    if (current, action) not in transitions:
        raise ValueError(f"Invalid simulation control transition: {action} from {current}")
    return transitions[(current, action)]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
