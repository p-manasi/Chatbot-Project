# tests/test_app.py
from app import app

def test_home_page_loads():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200

def test_chat_endpoint_rejects_empty_message():
    client = app.test_client()
    response = client.post("/api/chat", json={"message": ""})
    assert response.status_code == 400