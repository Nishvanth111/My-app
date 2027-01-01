from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_and_crud_flow():
    assert client.get("/api/v1/health").status_code == 200

    proj = client.post("/api/v1/projects", json={"name": "Station-Alpha", "description": "Modular twin"}).json()
    assert proj["name"] == "Station-Alpha"

    sub = client.post(
        "/api/v1/subsystems",
        json={
            "project_id": proj["id"],
            "name": "Generic-Thermal",
            "category": "thermal",
            "interface_info": {"protocol": "bus_v1", "units": "SI", "coordinate_frame": "body"},
        },
    ).json()
    assert sub["project_id"] == proj["id"]

    calc = client.post(
        "/api/v1/calculations",
        json={"domain": "orbital", "operation": "circular_orbit", "inputs": {"altitude_m": 400_000.0}},
    )
    assert calc.status_code == 200
    assert calc.json()["output_units"]["velocity_mps"] == "m/s"

    sim = client.post(
        "/api/v1/simulations",
        json={
            "subsystem_id": sub["id"],
            "simulation_type": "thermal_balance",
            "model_tier": "simplified_engineering",
            "configuration": {
                "heat_capacity_j_per_k": 50000.0,
                "area_m2": 10.0,
                "emissivity": 0.85,
                "initial_temp_k": 300.0,
                "duration_s": 600.0,
            },
        },
    )
    assert sim.status_code == 201
    assert sim.json()["status"] == "completed"

    upload = client.post(
        "/api/v1/files/upload",
        data={"project_id": proj["id"], "subsystem_id": sub["id"]},
        files={"upload": ("assembly.step", b"ISO-10303-21;END-ISO-10303-21;", "application/step")},
    )
    assert upload.status_code == 201
    assert upload.json()["metadata_json"]["requires_external_cad_conversion"] is True

    with client.websocket_connect("/api/v1/ws/telemetry") as ws:
        ws.send_json({
            "source_id": "sens_1",
            "subsystem_id": sub["id"],
            "timestamp": "2027-01-01T10:00:00Z",
            "data_type": "temperature",
            "value": 293.15,
            "unit": "K",
            "origin": "simulated",
        })
        echo = ws.receive_json()
        assert echo["origin"] == "simulated"
