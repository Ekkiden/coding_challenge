import json
from pathlib import Path
from fastapi.testclient import TestClient


def test_production_plan_payload3_response3(client: TestClient, example_payloads_dir: Path):
    """Test that calling production plan endpoint with payload3 returns response3."""
    # Load payload3
    payload_path = example_payloads_dir / "payload3.json"
    with open(payload_path, "r") as f:
        payload = json.load(f)
    
    # Load expected response3
    response_path = example_payloads_dir / "response3.json"
    with open(response_path, "r") as f:
        expected_response = json.load(f)
    
    # Make request to the endpoint
    response = client.post("/productionplan", json=payload)
    
    # Assert status code
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}. Response: {response.text}"
    
    # Get the actual response
    actual_response = response.json()
    
    # Convert both to lists of dicts with sorted keys for comparison
    # Sort by name to ensure consistent comparison
    expected_sorted = sorted(expected_response, key=lambda x: x["name"])
    actual_sorted = sorted(actual_response, key=lambda x: x["name"])
    
    # Assert response structure matches
    assert len(actual_sorted) == len(expected_sorted), \
        f"Expected {len(expected_sorted)} powerplants, got {len(actual_sorted)}"
    
    # Compare each powerplant allocation
    for expected, actual in zip(expected_sorted, actual_sorted):
        assert actual["name"] == expected["name"], \
            f"Powerplant name mismatch: expected {expected['name']}, got {actual['name']}"
        assert abs(actual["p"] - expected["p"]) < 0.01, \
            f"Power allocation mismatch for {expected['name']}: expected {expected['p']}, got {actual['p']}"
    
    # Also verify total power matches the load (within tolerance)
    total_power = sum(item["p"] for item in actual_response)
    expected_load = payload["load"]
    assert abs(total_power - expected_load) < 0.01, \
        f"Total power {total_power} does not match load {expected_load}"


def test_production_plan_endpoint_structure(client: TestClient):
    """Test that the production plan endpoint accepts valid structure."""
    payload = {
        "load": 100,
        "fuels": {
            "gas(euro/MWh)": 13.4,
            "kerosine(euro/MWh)": 50.8,
            "co2(euro/ton)": 20,
            "wind(%)": 60
        },
        "powerplants": [
            {
                "name": "windpark1",
                "type": "windturbine",
                "efficiency": 1,
                "pmin": 0,
                "pmax": 150
            }
        ]
    }
    
    response = client.post("/productionplan", json=payload)
    
    assert response.status_code == 200
    result = response.json()
    assert isinstance(result, list)
    assert len(result) > 0
    assert "name" in result[0]
    assert "p" in result[0]


def test_production_plan_all_powerplants_present(client: TestClient, example_payloads_dir: Path):
    """Test that all powerplants from the request are present in the response."""
    payload_path = example_payloads_dir / "payload3.json"
    with open(payload_path, "r") as f:
        payload = json.load(f)
    
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 200
    
    actual_response = response.json()
    input_powerplant_names = {pp["name"] for pp in payload["powerplants"]}
    output_powerplant_names = {item["name"] for item in actual_response}
    
    assert input_powerplant_names == output_powerplant_names, \
        f"Powerplant names in response don't match input. Expected: {input_powerplant_names}, Got: {output_powerplant_names}"


def test_production_plan_payload1_power_constraints(client: TestClient, example_payloads_dir: Path):
    """Test that power assignments for payload1 satisfy pmin <= p <= pmax constraints."""
    payload_path = example_payloads_dir / "payload1.json"
    with open(payload_path, "r") as f:
        payload = json.load(f)
    
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}. Response: {response.text}"
    
    actual_response = response.json()
    
    # Create a mapping of powerplant names to their pmin/pmax constraints
    powerplant_constraints = {
        pp["name"]: {"pmin": pp["pmin"], "pmax": pp["pmax"]}
        for pp in payload["powerplants"]
    }
    
    # Validate each power assignment
    for allocation in actual_response:
        name = allocation["name"]
        power = allocation["p"]
        
        assert name in powerplant_constraints, f"Powerplant {name} not found in input payload"
        
        pmin = powerplant_constraints[name]["pmin"]
        pmax = powerplant_constraints[name]["pmax"]
        
        # Power must be either 0 (plant turned off) or within [pmin, pmax] range
        if power > 0:
            assert power >= pmin, \
                f"Power allocation for {name} is {power}, which is below minimum {pmin} (plant is running but below minimum)"
            assert power <= pmax, \
                f"Power allocation for {name} is {power}, which is above maximum {pmax}"
        # If power is 0, it's acceptable (plant is turned off)
        assert power >= 0, f"Power allocation for {name} cannot be negative, got {power}"


def test_production_plan_payload2_power_constraints(client: TestClient, example_payloads_dir: Path):
    """Test that power assignments for payload2 satisfy pmin <= p <= pmax constraints."""
    payload_path = example_payloads_dir / "payload2.json"
    with open(payload_path, "r") as f:
        payload = json.load(f)
    
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}. Response: {response.text}"
    
    actual_response = response.json()
    
    # Create a mapping of powerplant names to their pmin/pmax constraints
    powerplant_constraints = {
        pp["name"]: {"pmin": pp["pmin"], "pmax": pp["pmax"]}
        for pp in payload["powerplants"]
    }
    
    # Validate each power assignment
    for allocation in actual_response:
        name = allocation["name"]
        power = allocation["p"]
        
        assert name in powerplant_constraints, f"Powerplant {name} not found in input payload"
        
        pmin = powerplant_constraints[name]["pmin"]
        pmax = powerplant_constraints[name]["pmax"]
        
        # Power must be either 0 (plant turned off) or within [pmin, pmax] range
        if power > 0:
            assert power >= pmin, \
                f"Power allocation for {name} is {power}, which is below minimum {pmin} (plant is running but below minimum)"
            assert power <= pmax, \
                f"Power allocation for {name} is {power}, which is above maximum {pmax}"
        # If power is 0, it's acceptable (plant is turned off)
        assert power >= 0, f"Power allocation for {name} cannot be negative, got {power}"


def test_production_plan_payload3_power_constraints(client: TestClient, example_payloads_dir: Path):
    """Test that power assignments for payload3 satisfy pmin <= p <= pmax constraints."""
    payload_path = example_payloads_dir / "payload3.json"
    with open(payload_path, "r") as f:
        payload = json.load(f)
    
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}. Response: {response.text}"
    
    actual_response = response.json()
    
    # Create a mapping of powerplant names to their pmin/pmax constraints
    powerplant_constraints = {
        pp["name"]: {"pmin": pp["pmin"], "pmax": pp["pmax"]}
        for pp in payload["powerplants"]
    }
    
    # Validate each power assignment
    for allocation in actual_response:
        name = allocation["name"]
        power = allocation["p"]
        
        assert name in powerplant_constraints, f"Powerplant {name} not found in input payload"
        
        pmin = powerplant_constraints[name]["pmin"]
        pmax = powerplant_constraints[name]["pmax"]
        
        # Power must be either 0 (plant turned off) or within [pmin, pmax] range
        if power > 0:
            assert power >= pmin, \
                f"Power allocation for {name} is {power}, which is below minimum {pmin} (plant is running but below minimum)"
            assert power <= pmax, \
                f"Power allocation for {name} is {power}, which is above maximum {pmax}"
        # If power is 0, it's acceptable (plant is turned off)
        assert power >= 0, f"Power allocation for {name} cannot be negative, got {power}"


def test_production_plan_payload1_total_power_matches_load(client: TestClient, example_payloads_dir: Path):
    """Test that total power generated for payload1 equals the requested load."""
    payload_path = example_payloads_dir / "payload1.json"
    with open(payload_path, "r") as f:
        payload = json.load(f)
    
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}. Response: {response.text}"
    
    actual_response = response.json()
    total_power = sum(item["p"] for item in actual_response)
    expected_load = payload["load"]
    
    assert abs(total_power - expected_load) < 0.01, \
        f"Total power {total_power} does not match load {expected_load}. Difference: {abs(total_power - expected_load)}"


def test_production_plan_payload2_total_power_matches_load(client: TestClient, example_payloads_dir: Path):
    """Test that total power generated for payload2 equals the requested load."""
    payload_path = example_payloads_dir / "payload2.json"
    with open(payload_path, "r") as f:
        payload = json.load(f)
    
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}. Response: {response.text}"
    
    actual_response = response.json()
    total_power = sum(item["p"] for item in actual_response)
    expected_load = payload["load"]
    
    assert abs(total_power - expected_load) < 0.01, \
        f"Total power {total_power} does not match load {expected_load}. Difference: {abs(total_power - expected_load)}"


def test_production_plan_payload3_total_power_matches_load(client: TestClient, example_payloads_dir: Path):
    """Test that total power generated for payload3 equals the requested load."""
    payload_path = example_payloads_dir / "payload3.json"
    with open(payload_path, "r") as f:
        payload = json.load(f)
    
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}. Response: {response.text}"
    
    actual_response = response.json()
    total_power = sum(item["p"] for item in actual_response)
    expected_load = payload["load"]
    
    assert abs(total_power - expected_load) < 0.01, \
        f"Total power {total_power} does not match load {expected_load}. Difference: {abs(total_power - expected_load)}"


def test_power_values_are_multiples_of_0_1(client: TestClient, example_payloads_dir: Path):
    """Test that all power values are multiples of 0.1 MWh for all payloads."""
    for payload_num in [1, 2, 3]:
        payload_path = example_payloads_dir / f"payload{payload_num}.json"
        with open(payload_path, "r") as f:
            payload = json.load(f)
        
        response = client.post("/productionplan", json=payload)
        assert response.status_code == 200, f"Payload{payload_num} failed with status {response.status_code}"
        
        actual_response = response.json()
        for item in actual_response:
            power = item["p"]
            # Check if power is a multiple of 0.1 (with small tolerance for floating point)
            remainder = abs((power * 10) % 1)
            assert remainder < 0.0001 or abs(remainder - 1) < 0.0001, \
                f"Power {power} for {item['name']} in payload{payload_num} is not a multiple of 0.1. Remainder: {remainder}"



def test_zero_load(client: TestClient):
    """Test that load of 0 results in all plants at 0."""
    payload = {
        "load": 0,
        "fuels": {
            "gas(euro/MWh)": 13.4,
            "kerosine(euro/MWh)": 50.8,
            "co2(euro/ton)": 20,
            "wind(%)": 60
        },
        "powerplants": [
            {
                "name": "gasfired1",
                "type": "gasfired",
                "efficiency": 0.53,
                "pmin": 100,
                "pmax": 460
            },
            {
                "name": "windpark1",
                "type": "windturbine",
                "efficiency": 1,
                "pmin": 0,
                "pmax": 150
            }
        ]
    }
    
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 200
    
    actual_response = response.json()
    total_power = sum(item["p"] for item in actual_response)
    assert abs(total_power) < 0.01, f"Total power should be 0 for load=0, got {total_power}"
    
    for item in actual_response:
        assert item["p"] == 0.0, f"Expected 0 for {item['name']} with load=0, got {item['p']}"


def test_production_plan_payload4_three_phase_approach(client: TestClient, example_payloads_dir: Path):
    """
    Test the 3-phase approach scenario where cheapest plant (plantA, pmin=100) 
    must be skipped because remaining load (50) < pmin, and next plant (plantB, pmin=40) 
    should be used instead.
    
    This validates that the algorithm correctly skips plants that can't handle 
    remaining load properly rather than forcing pmin and creating over-allocation.
    """
    payload_path = example_payloads_dir / "payload4.json"
    with open(payload_path, "r") as f:
        payload = json.load(f)
    
    response = client.post("/productionplan", json=payload)
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}. Response: {response.text}"
    
    actual_response = response.json()
    
    # Create mapping of allocations
    allocations = {item["name"]: item["p"] for item in actual_response}
    
    # Expected: plantA (cheapest, pmin=100) should be skipped (0) because 50 < 100
    #           plantB (pmin=40) should be used with 50 MWh (50 >= 40, fits in pmax=100)
    #           plantC (expensive) should be 0
    
    # Verify plantA is skipped (not used) because remaining load was too small for its pmin
    assert allocations.get("plantA", 0) == 0.0, \
        f"plantA (pmin=100) should be skipped when load=50, but got {allocations.get('plantA', 0)}"
    
    # Verify plantB is used correctly
    plantB_power = allocations.get("plantB", 0)
    assert plantB_power > 0, \
        f"plantB (pmin=40) should be used when load=50, but got {plantB_power}"
    assert plantB_power >= 40, \
        f"plantB power {plantB_power} should be >= pmin (40)"
    assert plantB_power <= 100, \
        f"plantB power {plantB_power} should be <= pmax (100)"
    
    # Verify plantC (most expensive) is not used
    assert allocations.get("plantC", 0) == 0.0, \
        f"plantC (expensive) should not be used, but got {allocations.get('plantC', 0)}"
    
    # Verify total equals load
    total_power = sum(allocations.values())
    expected_load = payload["load"]
    assert abs(total_power - expected_load) < 0.01, \
        f"Total power {total_power} does not match load {expected_load}"
    
    # Verify plantB has exactly 50 (or close due to rounding)
    assert abs(plantB_power - 50) < 0.1, \
        f"plantB should have approximately 50 MWh, but got {plantB_power}"