from datetime import datetime, timedelta


def test_sme_profile(client, sme_token):
    res = client.get("/api/sme/profile", headers={"Authorization": f"Bearer {sme_token}"})
    assert res.status_code == 200
    json_data = res.get_json()
    assert json_data["success"] is True
    assert "profile" in json_data


def test_sme_workflow_claim_and_schedule(client, employee_token, sme_token):
    # 1. Employee creates training request
    req_res = client.post("/api/employee/training/request", headers={"Authorization": f"Bearer {employee_token}"}, json={
        "skill_id": 1,
        "current_level": 1,
        "target_level": 3,
        "description": "Need mentoring in Python functions",
        "priority": "MEDIUM"
    })
    assert req_res.status_code == 201
    req_id = req_res.get_json()["request_id"]

    # 2. SME views available requests
    list_res = client.get("/api/sme/requests", headers={"Authorization": f"Bearer {sme_token}"})
    assert list_res.status_code == 200

    # 3. SME claims request
    claim_res = client.post(f"/api/sme/requests/{req_id}/claim", headers={"Authorization": f"Bearer {sme_token}"})
    assert claim_res.status_code == 200
    assert claim_res.get_json()["success"] is True

    # 4. SME schedules session
    start_time = (datetime.utcnow() + timedelta(days=1)).isoformat()
    end_time = (datetime.utcnow() + timedelta(days=1, hours=1)).isoformat()
    sched_res = client.post(f"/api/sme/requests/{req_id}/schedule", headers={"Authorization": f"Bearer {sme_token}"}, json={
        "title": "Python Deep Dive Session 1",
        "description": "Functions and Decorators",
        "scheduled_start": start_time,
        "scheduled_end": end_time,
        "meeting_url": "https://meet.google.com/abc-def-ghi"
    })
    assert sched_res.status_code == 201
    session_id = sched_res.get_json()["session"]["session_id"]

    # 5. SME adds a module
    mod_res = client.post(f"/api/sme/sessions/{session_id}/modules", headers={"Authorization": f"Bearer {sme_token}"}, json={
        "module_order": 1,
        "title": "Module 1: Arguments & Decorators",
        "description": "Core concepts",
        "scheduled_start": start_time,
        "scheduled_end": end_time,
        "meeting_url": "https://meet.google.com/abc-def-ghi"
    })
    assert mod_res.status_code == 201
    assert mod_res.get_json()["success"] is True

    # 6. Employee views upcoming training
    up_res = client.get("/api/employee/training/upcoming", headers={"Authorization": f"Bearer {employee_token}"})
    assert up_res.status_code == 200
    sessions = up_res.get_json()["sessions"]
    assert len(sessions) > 0
    assert len(sessions[0]["modules"]) > 0

    # 7. SME completes session
    comp_res = client.post(f"/api/sme/sessions/{session_id}/complete", headers={"Authorization": f"Bearer {sme_token}"}, json={
        "post_level": 3,
        "comments": "Great progress by employee"
    })
    assert comp_res.status_code == 200

    # 8. Employee submits feedback
    feed_res = client.post(f"/api/sme/sessions/{session_id}/feedback", headers={"Authorization": f"Bearer {employee_token}"}, json={
        "rating": 5,
        "comments": "Excellent explanation and hands-on examples!"
    })
    assert feed_res.status_code == 201
    assert feed_res.get_json()["success"] is True
