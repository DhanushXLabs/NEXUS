import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from app.main import app
from app.core.config import settings


@pytest.fixture(scope="session")
def db():
    return MongoClient(settings.MONGODB_URI)[settings.MONGODB_DB_NAME]


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


@pytest.fixture
def user_token(client, db):
    import time
    email = f"t{int(time.time() * 1000)}@example.com"
    res = client.post(
        "/api/auth/register",
        json={"name": "Test User", "email": email, "password": "Test@12345"},
    )
    assert res.status_code == 201, res.text
    return res.json()["access_token"], email


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["database"] == "connected"


def test_register_and_me(client, user_token):
    token, email = user_token
    r = client.get("/api/auth/me", headers=auth_headers(token))
    assert r.status_code == 200
    assert r.json()["email"] == email


def test_duplicate_register(client, user_token):
    token, email = user_token
    r = client.post(
        "/api/auth/register",
        json={"name": "Dup", "email": email, "password": "Test@12345"},
    )
    assert r.status_code == 409


def test_wrong_password(client, user_token):
    token, email = user_token
    r = client.post(
        "/api/auth/login", json={"email": email, "password": "Wrong@123"}
    )
    assert r.status_code == 401


def test_no_auth_rejected(client):
    r = client.get("/api/auth/me")
    assert r.status_code == 401


def test_text_analysis(client, user_token):
    token, _ = user_token
    text = (
        "Photosynthesis converts light energy into chemical energy. "
        "Chlorophyll absorbs sunlight. Water splits into oxygen and hydrogen."
    )
    r = client.post(
        "/api/analyze/text",
        json={"content": text, "title": "t"},
        headers=auth_headers(token),
    )
    assert r.status_code == 200
    body = r.json()
    assert 0 <= body["ai_likelihood"] <= 100
    assert 0 <= body["quality_score"] <= 100
    assert "ai_verdict" in body["metrics"]
    assert len(body["issues"]) > 0


def test_code_analysis(client, user_token):
    token, _ = user_token
    code = "def add(a, b):\n    \"\"\"Add.\"\"\"\n    return a + b\n"
    r = client.post(
        "/api/analyze/code",
        json={"code": code, "language": "python"},
        headers=auth_headers(token),
    )
    assert r.status_code == 200
    body = r.json()
    assert body["metrics"]["syntax_ok"] is True
    assert 0 <= body["ai_likelihood"] <= 100


def test_code_syntax_error(client, user_token):
    token, _ = user_token
    r = client.post(
        "/api/analyze/code",
        json={"code": "def broken(:", "language": "python"},
        headers=auth_headers(token),
    )
    assert r.status_code == 200
    body = r.json()
    assert body["metrics"]["syntax_ok"] is False
    assert "ai_verdict" in body["metrics"]
    assert "ai_confidence" in body["metrics"]


def test_code_ai_likelihood_calibration(client, user_token):
    token, _ = user_token
    h = auth_headers(token)

    ai_python = """from dataclasses import dataclass
from typing import Optional

@dataclass
class User:
    name: str
    email: str
    age: Optional[int] = None

    def is_adult(self) -> bool:
        return self.age is not None and self.age >= 18

    def display(self) -> str:
        return f"{self.name} <{self.email}>"

if __name__ == "__main__":
    user = User(name="Alice", email="alice@example.com", age=30)
    print(user.display())
"""
    human_python = """def f(x):
    # TODO fix this later
    print(x)
    tmp = x + 1
    if tmp > 0:
        if tmp < 100:
            print("ok")
    return tmp
"""
    r_ai = client.post(
        "/api/analyze/code",
        json={"code": ai_python, "language": "python"},
        headers=h,
    )
    r_human = client.post(
        "/api/analyze/code",
        json={"code": human_python, "language": "python"},
        headers=h,
    )
    assert r_ai.status_code == 200 and r_human.status_code == 200
    assert r_ai.json()["ai_likelihood"] > r_human.json()["ai_likelihood"] + 20
    assert r_human.json()["metrics"]["ai_verdict"] == "Likely human-written"
    assert r_ai.json()["metrics"]["ai_verdict"] != "Likely human-written"

    ai_js = """/**
 * Calculates the total price of all items in the cart.
 * @param {Array} items - The list of cart items.
 * @returns {number} The total price.
 */
const calculateTotal = (items) => {
    const result = items.filter((item) => item.active).map((item) => item.price);
    return result.reduce((acc, value) => acc + value, 0);
};
"""
    r_js = client.post(
        "/api/analyze/code",
        json={"code": ai_js, "language": "javascript"},
        headers=h,
    )
    assert r_js.status_code == 200
    assert r_js.json()["ai_likelihood"] >= 60
    assert r_js.json()["metrics"]["ai_verdict"] == "Likely AI-assisted"


def test_transform_text(client, user_token):
    token, _ = user_token
    text = "In order to facilitate the comprehension of the material, it is necessary to utilize numerous examples."
    r = client.post(
        "/api/analyze/text", json={"content": text}, headers=auth_headers(token)
    )
    assert r.status_code == 200
    aid = r.json()["analysis_id"]
    r2 = client.post(
        "/api/transform/text",
        json={"analysis_id": aid},
        headers=auth_headers(token),
    )
    assert r2.status_code == 200
    body = r2.json()
    assert body["method"] in ("rule-based", "ai:gemini-3.1-flash-lite", "ai:gpt-4o-mini")
    assert "ai_likelihood" in body["after_scores"]


def test_verify_flow(client, user_token):
    token, _ = user_token
    text = (
        "Photosynthesis converts light energy into chemical energy. "
        "Chlorophyll absorbs sunlight. Water splits into oxygen and hydrogen."
    )
    r = client.post(
        "/api/analyze/text", json={"content": text}, headers=auth_headers(token)
    )
    aid = r.json()["analysis_id"]
    r = client.post(
        "/api/verify/generate",
        json={"analysis_id": aid, "num_questions": 5},
        headers=auth_headers(token),
    )
    assert r.status_code == 200
    test = r.json()
    assert len(test["questions"]) == 5
    assert "correct_index" not in test["questions"][0]
    answers = [{"question_id": q["question_id"], "answer": "x"} for q in test["questions"]]
    r = client.post(
        "/api/verify/submit",
        json={"test_id": test["test_id"], "answers": answers},
        headers=auth_headers(token),
    )
    assert r.status_code == 200
    assert 0 <= r.json()["score"] <= 100


def test_history_and_report(client, user_token):
    token, _ = user_token
    r = client.get("/api/history", headers=auth_headers(token))
    assert r.status_code == 200
    if r.json()["items"]:
        aid = r.json()["items"][0]["analysis_id"]
        r2 = client.get(f"/api/history/{aid}", headers=auth_headers(token))
        assert r2.status_code == 200
        r3 = client.get(f"/api/history/{aid}/report", headers=auth_headers(token))
        assert r3.status_code == 200


def test_dashboard_summary(client, user_token):
    token, _ = user_token
    h = auth_headers(token)
    r = client.get("/api/history/summary", headers=h)
    assert r.status_code == 200
    assert r.json() == {
        "total_analyses": 0,
        "rewrites_done": 0,
        "bugs_found": 0,
        "verification_tests": 0,
        "recent": [],
    }

    a = client.post(
        "/api/analyze/text",
        json={"content": "In order to facilitate understanding, utilize clear examples."},
        headers=h,
    )
    assert a.status_code == 200
    aid = a.json()["analysis_id"]
    assert client.post(
        "/api/transform/text", json={"analysis_id": aid}, headers=h
    ).status_code == 200
    assert client.post(
        "/api/verify/generate",
        json={"analysis_id": aid, "num_questions": 3},
        headers=h,
    ).status_code == 200

    summary = client.get("/api/history/summary", headers=h).json()
    assert summary["total_analyses"] == 1
    assert summary["rewrites_done"] == 1
    assert summary["verification_tests"] == 1
    assert summary["bugs_found"] == len(a.json()["issues"])
    assert summary["recent"][0]["analysis_id"] == aid
    assert summary["recent"][0]["input_type"] == "text"


def test_cross_user_isolation(client):
    import time
    e1 = f"a{int(time.time() * 1000)}@example.com"
    e2 = f"b{int(time.time() * 1000)}@example.com"
    t1 = client.post(
        "/api/auth/register",
        json={"name": "User A", "email": e1, "password": "Test@12345"},
    )
    assert t1.status_code == 201, t1.text
    t1 = t1.json()["access_token"]
    t2 = client.post(
        "/api/auth/register",
        json={"name": "User B", "email": e2, "password": "Test@12345"},
    )
    assert t2.status_code == 201, t2.text
    t2 = t2.json()["access_token"]
    an = client.post(
        "/api/analyze/text",
        json={"content": "Some content for testing isolation between users."},
        headers=auth_headers(t1),
    ).json()["analysis_id"]
    r = client.get(f"/api/history/{an}", headers=auth_headers(t2))
    assert r.status_code == 404


def test_history_search(client, user_token):
    import time
    token, _ = user_token
    marker = f"zelda{int(time.time() * 1000)}"
    ids = []
    for title in (f"{marker} Notes", "Unrelated Draft"):
        r = client.post(
            "/api/analyze/text",
            json={"content": "Some searchable content for history filtering.", "title": title},
            headers=auth_headers(token),
        )
        assert r.status_code == 200, r.text
        ids.append(r.json()["analysis_id"])

    r = client.get("/api/history", params={"q": marker}, headers=auth_headers(token))
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["total"] == 1
    assert body["items"][0]["analysis_id"] == ids[0]
    assert body["items"][0]["title"] == f"{marker} Notes"

    r = client.get("/api/history", params={"q": "text"}, headers=auth_headers(token))
    assert r.status_code == 200
    assert all(item["analysis_id"] in ids for item in r.json()["items"])


def test_file_upload(client, user_token):
    token, _ = user_token
    r = client.post(
        "/api/analyze/upload",
        files={"file": ("notes.txt", b"Photosynthesis converts light energy into chemical energy.", "text/plain")},
        headers=auth_headers(token),
    )
    assert r.status_code == 200, r.text
    assert r.json()["input_type"] == "text"
    assert r.json()["file_name"] == "notes.txt"

    r = client.post(
        "/api/analyze/upload",
        files={"file": ("add.py", b"def add(a, b):\n    return a + b\n", "text/x-python")},
        headers=auth_headers(token),
    )
    assert r.status_code == 200, r.text
    assert r.json()["input_type"] == "code"
    assert r.json()["language"] == "python"


def test_pdf_and_docx_upload_extraction(client, user_token):
    import io

    import fitz
    from docx import Document

    token, _ = user_token
    h = auth_headers(token)
    sample = "Photosynthesis converts light energy into chemical energy and oxygen."

    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), sample)
    pdf_bytes = pdf.tobytes()
    pdf.close()
    r = client.post(
        "/api/analyze/upload",
        files={"file": ("notes.pdf", pdf_bytes, "application/pdf")},
        headers=h,
    )
    assert r.status_code == 200, r.text
    assert r.json()["input_type"] == "text"
    assert r.json()["file_name"] == "notes.pdf"
    pdf_detail = client.get(f"/api/history/{r.json()['analysis_id']}", headers=h)
    assert pdf_detail.status_code == 200, pdf_detail.text
    assert "Photosynthesis" in pdf_detail.json()["original_content"]

    doc = Document()
    doc.add_paragraph(sample)
    docx_buf = io.BytesIO()
    doc.save(docx_buf)
    r = client.post(
        "/api/analyze/upload",
        files={
            "file": (
                "notes.docx",
                docx_buf.getvalue(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        headers=h,
    )
    assert r.status_code == 200, r.text
    assert r.json()["input_type"] == "text"
    docx_detail = client.get(f"/api/history/{r.json()['analysis_id']}", headers=h)
    assert docx_detail.status_code == 200, docx_detail.text
    assert "Photosynthesis" in docx_detail.json()["original_content"]


def test_content_type_detection_and_mismatch(client, user_token):
    token, _ = user_token
    h = auth_headers(token)

    code = "def add(a, b):\n    return a + b\n"
    prose = "Photosynthesis converts light energy into chemical energy."

    r = client.post("/api/analyze/detect", json={"content": code}, headers=h)
    assert r.status_code == 200, r.text
    assert r.json() == {"kind": "code", "language": "python"}

    r = client.post("/api/analyze/detect", json={"content": prose}, headers=h)
    assert r.status_code == 200
    assert r.json() == {"kind": "text", "language": None}

    r = client.post("/api/analyze/detect", json={"content": "const x = 1;"}, headers=h)
    assert r.json() == {"kind": "code", "language": "javascript"}

    r = client.post("/api/analyze/text", json={"content": code}, headers=h)
    assert r.status_code == 422
    assert "Code Analysis module" in r.json()["detail"]

    r = client.post(
        "/api/analyze/code", json={"code": prose, "language": "python"}, headers=h
    )
    assert r.status_code == 422
    assert "Text Analysis module" in r.json()["detail"]

    r = client.post(
        "/api/analyze/upload",
        files={"file": ("notes.txt", code.encode(), "text/plain")},
        headers=h,
    )
    assert r.status_code == 422
    assert "Code Analysis module" in r.json()["detail"]


def test_profile_security_and_activity(client, user_token):
    token, email = user_token
    h = auth_headers(token)

    r = client.patch("/api/auth/me", json={"name": "Renamed User", "email": email}, headers=h)
    assert r.status_code == 200, r.text
    assert r.json()["name"] == "Renamed User"

    r = client.post(
        "/api/auth/change-password",
        json={"current_password": "Wrong@123", "new_password": "NewPass@123"},
        headers=h,
    )
    assert r.status_code == 400

    r = client.post(
        "/api/auth/change-password",
        json={"current_password": "Test@12345", "new_password": "NewPass@123"},
        headers=h,
    )
    assert r.status_code == 200, r.text

    r = client.post("/api/auth/login", json={"email": email, "password": "NewPass@123"})
    assert r.status_code == 200

    r = client.get("/api/auth/activity", headers=h)
    assert r.status_code == 200, r.text
    actions = {item["action"] for item in r.json()["items"]}
    assert "profile_updated" in actions
    assert "password_changed" in actions


def test_forgot_password_email_otp_flow(client, user_token, monkeypatch):
    import time

    _, email = user_token
    sent = {}

    def fake_send(to, otp, db=None):
        sent["to"] = to
        sent["otp"] = otp
        return True

    monkeypatch.setattr("app.services.password_reset.send_otp_email", fake_send)
    r = client.post("/api/auth/forgot-password", json={"email": email})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["delivery"] == "email"
    assert "otp" not in body
    assert sent["to"] == email
    assert len(sent["otp"]) == 6
    assert sent["otp"] not in r.text

    bad = client.post(
        "/api/auth/verify-otp", json={"email": email, "otp": "000000"}
    )
    assert bad.status_code == 400

    ok = client.post(
        "/api/auth/verify-otp", json={"email": email, "otp": sent["otp"]}
    )
    assert ok.status_code == 200, ok.text
    reset_token = ok.json()["reset_token"]

    new_password = f"Reset@{int(time.time() * 1000) % 100000}"
    reset = client.post(
        "/api/auth/reset-password",
        json={"reset_token": reset_token, "new_password": new_password},
    )
    assert reset.status_code == 200, reset.text
    assert client.post(
        "/api/auth/login", json={"email": email, "password": new_password}
    ).status_code == 200

    # Unknown email keeps the generic response and never exposes a code.
    unknown = client.post(
        "/api/auth/forgot-password", json={"email": "nobody@example.com"}
    )
    assert unknown.status_code == 200
    assert "otp" not in unknown.json()


def test_forgot_password_email_failure_returns_503_without_otp(
    client, db, user_token, monkeypatch
):
    _, email = user_token
    monkeypatch.setattr(
        "app.services.password_reset.send_otp_email",
        lambda to, otp, db=None: False,
    )
    r = client.post("/api/auth/forgot-password", json={"email": email})
    assert r.status_code == 503, r.text
    assert set(r.json()) == {"detail"}
    assert "otp" not in r.text.lower()
    assert not any(ch.isdigit() for ch in r.text)
    assert db.password_resets.find_one({"email": email, "used": False}) is None


def test_smtp_password_encryption_roundtrip():
    from app.services.emailer import decrypt_smtp_password, encrypt_smtp_password

    secret = "abcd efgh ijkl mnop"
    token = encrypt_smtp_password(secret)
    assert token != secret
    assert decrypt_smtp_password(token) == secret


def test_admin_dashboard_endpoints(client, db, user_token):
    token, email = user_token
    h = auth_headers(token)

    assert client.get("/api/admin/stats", headers=h).status_code == 403
    assert client.get("/api/admin/users", headers=h).status_code == 403
    assert client.get("/api/admin/audit-logs", headers=h).status_code == 403

    user = db.users.find_one({"email": email})
    db.users.update_one({"_id": user["_id"]}, {"$set": {"role": "admin"}})
    try:
        r = client.get("/api/admin/stats", headers=h)
        assert r.status_code == 200, r.text
        assert r.json()["total_users"] >= 1
        assert isinstance(r.json()["analyses_per_day"], list)

        r = client.get("/api/admin/users", headers=h)
        assert r.status_code == 200, r.text
        assert any(u["email"] == email for u in r.json())

        r = client.patch(
            f"/api/admin/users/{user['_id']}/status",
            json={"status": "blocked"},
            headers=h,
        )
        assert r.status_code == 400

        r = client.get("/api/admin/audit-logs", headers=h)
        assert r.status_code == 200, r.text
        assert isinstance(r.json(), list)
    finally:
        db.users.update_one({"_id": user["_id"]}, {"$set": {"role": "user"}})
