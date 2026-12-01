def test_root_endpoint(client):
    res = client.get("/")
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert "SkillSync" in json_data["name"]


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert json_data["status"] == "healthy"