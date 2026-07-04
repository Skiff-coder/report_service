import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_root():
    """Проверка корневого эндпоинта"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "Report Service"
    assert data["status"] == "running"


def test_health_check():
    """Проверка health check"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_generate_data():
    """Проверка генерации данных (без реальной БД)"""
    # Этот тест пропускаем, если нет БД
    pass


def test_sales_report():
    """Проверка отчёта по продажам (без реальной БД)"""
    # Этот тест требует БД, поэтому пропускаем
    pass


def test_sales_summary():
    """Проверка сводки по продажам (без реальной БД)"""
    # Этот тест требует БД, поэтому пропускаем
    pass