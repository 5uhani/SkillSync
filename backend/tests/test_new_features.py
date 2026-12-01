import json
from app.models import UserSkill, QuestionBank


def test_match_me_buddy_request(client, employee_token, sme_token, app):
    headers_emp = {"Authorization": f"Bearer {employee_token}"}
    headers_sme = {"Authorization": f"Bearer {sme_token}"}

    with app.app_context():
        # Setup SME skill in Python
        from app.extensions import db
        sme_skill = UserSkill(
            user_id=4,
            skill_id=1,
            is_sme=True,
            validated_level=5,
            validation_status="VALIDATED"
        )
        db.session.add(sme_skill)
        db.session.commit()

    # 1. Employee previews 'Match Me'
    res = client.post(
        "/api/employee/match-me",
        headers=headers_emp,
        json={"skill_id": 1, "auto_request": True, "notes": "Need help with Python async"}
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert "best_match" in data
    assert data["best_match"]["sme_id"] == 4
    assert data["best_match"]["location_matched"] is True
    assert data["best_match"]["dept_matched"] is True
    assert data["buddy_request"] is not None

    # 2. SME views incoming buddy requests
    res_sme = client.get("/api/sme/buddy-requests", headers=headers_sme)
    assert res_sme.status_code == 200
    sme_data = res_sme.get_json()
    assert len(sme_data["buddy_requests"]) >= 1

    buddy_req_id = sme_data["buddy_requests"][0]["buddy_request_id"]

    # 3. SME accepts the buddy request
    res_accept = client.post(
        f"/api/sme/buddy-requests/{buddy_req_id}/respond",
        headers=headers_sme,
        json={"status": "ACCEPTED", "response_notes": "Glad to mentor you!"}
    )
    assert res_accept.status_code == 200
    assert res_accept.get_json()["buddy_request"]["status"] == "ACCEPTED"


def test_quiz_and_leaderboard(client, employee_token, app):
    headers = {"Authorization": f"Bearer {employee_token}"}

    # 1. Get available quiz skills
    res = client.get("/api/quiz/skills", headers=headers)
    assert res.status_code == 200
    skills = res.get_json()["skills"]
    assert len(skills) > 0

    # 2. Start a quiz
    res_start = client.get("/api/quiz/start/1?count=3", headers=headers)
    assert res_start.status_code == 200
    quiz_data = res_start.get_json()["quiz"]
    questions = quiz_data["questions"]
    assert len(questions) > 0

    # 3. Submit quiz answers
    answers = [{"question_id": q["question_id"], "selected_option_index": 1} for q in questions]
    res_submit = client.post(
        "/api/quiz/submit",
        headers=headers,
        json={"skill_id": 1, "answers": answers, "time_taken_seconds": 45}
    )
    assert res_submit.status_code == 200
    eval_data = res_submit.get_json()["evaluation"]
    assert "score_percentage" in eval_data
    assert "evaluated_level" in eval_data

    # 4. View Leaderboard (weekly, daily, monthly)
    for period in ["daily", "weekly", "monthly", "all_time"]:
        res_lead = client.get(f"/api/quiz/leaderboard?period={period}", headers=headers)
        assert res_lead.status_code == 200
        assert res_lead.get_json()["success"] is True

    # 5. Check user quiz history
    res_hist = client.get("/api/quiz/history", headers=headers)
    assert res_hist.status_code == 200
    assert len(res_hist.get_json()["history"]) >= 1


def test_faculty_guild_and_capacity(client, sme_token, employee_token):
    headers_sme = {"Authorization": f"Bearer {sme_token}"}
    headers_emp = {"Authorization": f"Bearer {employee_token}"}

    # 1. Get faculty guild directory
    res_dir = client.get("/api/faculty/guild", headers=headers_emp)
    assert res_dir.status_code == 200
    guild_data = res_dir.get_json()["faculty_members"]
    assert len(guild_data) >= 1

    # 2. SME updates capacity and bandwidth
    res_cap = client.patch(
        "/api/faculty/capacity",
        headers=headers_sme,
        json={"is_available": True, "weekly_capacity_hours": 8.0, "bio": "Senior Cloud Faculty"}
    )
    assert res_cap.status_code == 200
    assert res_cap.get_json()["profile"]["weekly_capacity_hours"] == 8.0

    # 3. Get guild analytics
    res_analytics = client.get("/api/faculty/analytics", headers=headers_emp)
    assert res_analytics.status_code == 200
    assert res_analytics.get_json()["analytics"]["total_faculty_members"] >= 1


def test_external_course_search(client, employee_token):
    headers = {"Authorization": f"Bearer {employee_token}"}

    # Search Python across YouTube, Coursera, Udemy
    res = client.get("/api/external/courses/search?skill=Python&provider=all", headers=headers)
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert len(data["external_resources"]) >= 1
    assert any(r["provider"] == "YouTube" for r in data["external_resources"])


def test_ai_market_trends_and_recommendations(client, employee_token):
    headers = {"Authorization": f"Bearer {employee_token}"}

    # 1. Market trends
    res_trends = client.get("/api/ai/market-trends", headers=headers)
    assert res_trends.status_code == 200
    assert "market_trends" in res_trends.get_json()

    # 2. AI recommendations
    res_recs = client.get("/api/ai/recommendations", headers=headers)
    assert res_recs.status_code == 200
    assert "recommendations" in res_recs.get_json()
