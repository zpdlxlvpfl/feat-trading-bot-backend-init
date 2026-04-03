import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///./test_trading_bot.db"

engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(setup_db):
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_user_settings(client):
    payload = {
        "display_name": "Alice",
        "email": "alice@example.com",
        "risk_tolerance": "low",
        "max_trade_amount": 500.0,
        "auto_trading_enabled": False,
        "preferred_currency": "USD",
        "notification_enabled": True,
    }
    response = client.post("/users/user_001/settings", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["user_id"] == "user_001"
    assert data["display_name"] == "Alice"
    assert data["risk_tolerance"] == "low"
    assert data["max_trade_amount"] == 500.0


def test_create_user_settings_conflict(client):
    payload = {"risk_tolerance": "medium", "max_trade_amount": 1000.0}
    client.post("/users/user_001/settings", json=payload)
    response = client.post("/users/user_001/settings", json=payload)
    assert response.status_code == 409


def test_get_user_settings(client):
    payload = {"display_name": "Bob", "max_trade_amount": 750.0}
    client.post("/users/user_002/settings", json=payload)
    response = client.get("/users/user_002/settings")
    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == "user_002"
    assert data["display_name"] == "Bob"


def test_get_user_settings_not_found(client):
    response = client.get("/users/nonexistent/settings")
    assert response.status_code == 404


def test_update_user_settings(client):
    client.post(
        "/users/user_003/settings",
        json={"display_name": "Charlie", "max_trade_amount": 1000.0},
    )
    update_payload = {
        "display_name": "Charlie Updated",
        "max_trade_amount": 2000.0,
        "risk_tolerance": "high",
        "auto_trading_enabled": True,
        "preferred_currency": "EUR",
        "notification_enabled": False,
    }
    response = client.put("/users/user_003/settings", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["display_name"] == "Charlie Updated"
    assert data["max_trade_amount"] == 2000.0
    assert data["risk_tolerance"] == "high"
    assert data["auto_trading_enabled"] is True
    assert data["preferred_currency"] == "EUR"


def test_update_user_settings_not_found(client):
    response = client.put(
        "/users/nonexistent/settings", json={"max_trade_amount": 100.0}
    )
    assert response.status_code == 404


def test_delete_user_settings(client):
    client.post("/users/user_004/settings", json={"max_trade_amount": 1000.0})
    response = client.delete("/users/user_004/settings")
    assert response.status_code == 204
    # Confirm deletion
    get_response = client.get("/users/user_004/settings")
    assert get_response.status_code == 404


def test_delete_user_settings_not_found(client):
    response = client.delete("/users/nonexistent/settings")
    assert response.status_code == 404
