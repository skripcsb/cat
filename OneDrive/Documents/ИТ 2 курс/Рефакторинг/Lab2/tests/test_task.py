import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.db import get_db, Session
from src.models import Task, User

from fastapi.testclient import TestClient
from src.main import app

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def db():
    session = Session()
    yield session
    session.rollback()

@pytest.fixture
def user(db):
    user = User(name="Test User", email="test@example.com")
    db.add(user)
    db.commit()
    return user

@pytest.fixture
def task(db, user):
    task = Task(title="Test Task", description="Test Description", user_id=user.id)
    db.add(task)
    db.commit()
    return task

def test_create_task(client, db, user):
    response = client.post("/tasks/", json={"title": "New Task", "user_id": user.id})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "New Task"

def test_get_task(client, db, task):
    response = client.get(f"/tasks/{task.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Task"

def test_update_task(client, db, task):
    response = client.put(f"/tasks/{task.id}", json={"completed": True})
    assert response.status_code == 200
    data = response.json()
    assert data["completed"] is True

def test_delete_task(client, db, task):
    response = client.delete(f"/tasks/{task.id}")
    assert response.status_code == 204
    deleted_task = db.query(Task).filter_by(id=task.id).first()
    assert deleted_task is None

def test_create_task_with_auth(client, db, user):
    token = generate_jwt_token(user)  
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post("/tasks/", json={"title": "New Task"}, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "New Task"

def test_global_exception_handler(client):
    response = client.get("/tasks/invalid_endpoint")
    assert response.status_code == 500
    data = response.json()
    assert "Internal Server Error" in data["message"]