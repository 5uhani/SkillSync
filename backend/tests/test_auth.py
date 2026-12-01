def test_get_roles(client):
    res = client.get("/api/auth/roles/EMP001")
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert "EMPLOYEE" in json_data["roles"]


def test_get_roles_manager(client):
    res = client.get("/api/auth/roles/MGR001")
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert json_data["multiple_roles"] is True
    assert "EMPLOYEE" in json_data["roles"]
    assert "MANAGER" in json_data["roles"]


def test_login_success_single_role(client):
    res = client.post("/api/auth/login", json={
        "employee_code": "EMP001",
        "password": "Password@123"
    })
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert "access_token" in json_data
    assert "EMPLOYEE" in json_data["user"]["roles"]


def test_login_multiple_roles_requires_selection(client):
    # Manager has multiple roles; calling without role should require selection
    res = client.post("/api/auth/login", json={
        "employee_code": "MGR001",
        "password": "Password@123"
    })
    assert res.status_code == 400
    json_data = res.get_json()
    assert json_data["success"] is False
    assert "Role selection required" in json_data["message"]


def test_login_multiple_roles_with_selection(client):
    res = client.post("/api/auth/login", json={
        "employee_code": "MGR001",
        "password": "Password@123",
        "role": "MANAGER"
    })
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert "MANAGER" in json_data["user"]["roles"]


def test_login_invalid_password(client):
    res = client.post("/api/auth/login", json={
        "employee_code": "EMP001",
        "password": "WrongPassword"
    })
    assert res.status_code == 401
    json_data = res.get_json()
    assert json_data["success"] is False


def test_admin_login_success(client):
    res = client.post("/api/auth/admin/login", json={
        "employee_code": "ADMIN001",
        "password": "Admin@123"
    })
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert "ADMIN" in json_data["user"]["roles"]


def test_admin_login_forbidden_for_regular_employee(client):
    res = client.post("/api/auth/admin/login", json={
        "employee_code": "EMP001",
        "password": "Password@123"
    })
    assert res.status_code == 403
    json_data = res.get_json()
    assert json_data["success"] is False
