"""Тесты FastAPI-приложения (main.py)."""
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_neutral():
    response = client.post("/predict/", json={"text": "Спасибо за полезный доклад!"})
    data = response.json()
    assert response.status_code == 200
    assert data["is_toxic"] is False
    assert "non-toxic" in data["labels"]


def test_predict_toxic():
    response = client.post("/predict/", json={"text": "Ты полный идиот, заткнись!"})
    data = response.json()
    assert response.status_code == 200
    assert data["is_toxic"] is True


def test_predict_empty_text_validation():
    response = client.post("/predict/", json={"text": ""})
    assert response.status_code == 422
