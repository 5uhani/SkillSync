def test_employee_profile(client, employee_token):
    res = client.get("/api/employee/profile", headers={"Authorization": f"Bearer {employee_token}"})
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert json_data["user"]["employee_code"] == "EMP001"
    assert "skills" in json_data


def test_employee_add_skill(client, employee_token):
    res = client.post("/api/employee/skills", headers={"Authorization": f"Bearer {employee_token}"}, json={
        "skill_id": 1,
        "self_level": 3,
        "target_level": 5,
        "years_experience": 2.5
    })
    assert res.status_code == 201
    json_data = res.get_json()
    assert json_data["success"] is True
    assert json_data["skill"]["self_level"] == 3


def test_employee_request_training(client, employee_token):
    res = client.post("/api/employee/training/request", headers={"Authorization": f"Bearer {employee_token}"}, json={
        "skill_id": 1,
        "current_level": 2,
        "target_level": 4,
        "description": "Want to learn Python for Project Alpha",
        "priority": "HIGH",
        "preferred_duration_minutes": 60
    })
    assert res.status_code == 201
    json_data = res.get_json()
    assert json_data["success"] is True
    assert json_data["training_request"]["priority"] == "HIGH"
    assert json_data["training_request"]["status"] == "PENDING"


def test_employee_notifications(client, employee_token):
    res = client.get("/api/employee/notifications", headers={"Authorization": f"Bearer {employee_token}"})
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert isinstance(json_data["notifications"], list)
