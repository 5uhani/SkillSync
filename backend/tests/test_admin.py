def test_admin_dashboard(client, admin_token):
    res = client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert "users" in json_data["dashboard"]
    assert "skills" in json_data["dashboard"]


def test_admin_create_employee_json(client, admin_token):
    res = client.post("/api/admin/employees", headers={"Authorization": f"Bearer {admin_token}"}, json={
        "employee_code": "EMP002",
        "full_name": "Alice Smith",
        "email": "alice@example.com",
        "password": "Password@123",
        "department_id": 1,
        "location_id": 1,
        "experience_level": "SENIOR",
        "roles": ["EMPLOYEE"]
    })
    assert res.status_code == 201
    json_data = res.get_json()
    assert json_data["success"] is True
    assert json_data["employee"]["employee_code"] == "EMP002"


def test_admin_update_employee(client, admin_token):
    res = client.put("/api/admin/employees/2", headers={"Authorization": f"Bearer {admin_token}"}, json={
        "full_name": "John Updated Doe",
        "experience_level": "LEAD"
    })
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert json_data["employee"]["full_name"] == "John Updated Doe"


def test_admin_soft_delete_employee(client, admin_token):
    res = client.delete("/api/admin/employees/2", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True

    # Check that deactivated employee cannot login
    login_res = client.post("/api/auth/login", json={
        "employee_code": "EMP001",
        "password": "Password@123"
    })
    assert login_res.status_code in [401, 404]


def test_admin_create_skill(client, admin_token):
    res = client.post("/api/admin/skills", headers={"Authorization": f"Bearer {admin_token}"}, json={
        "category_id": 1,
        "skill_name": "Kubernetes",
        "description": "Container orchestration",
        "max_level": 5
    })
    assert res.status_code == 201
    json_data = res.get_json()
    assert json_data["success"] is True
    assert json_data["skill"]["skill_name"] == "Kubernetes"


def test_admin_create_course(client, admin_token):
    res = client.post("/api/admin/courses", headers={"Authorization": f"Bearer {admin_token}"}, json={
        "title": "Mastering Kubernetes in Production",
        "provider": "SkillSync Internal",
        "difficulty": "ADVANCED",
        "duration_hours": 20.5,
        "is_internal": True
    })
    assert res.status_code == 201
    json_data = res.get_json()
    assert json_data["success"] is True
    assert json_data["course"]["title"] == "Mastering Kubernetes in Production"


def test_admin_endpoints_forbidden_without_admin_role(client, employee_token):
    res = client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {employee_token}"})
    assert res.status_code == 403
    json_data = res.get_json()
    assert json_data["success"] is False
