from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import TaskStatus

client = TestClient(app)


def test_health() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_task_default_status() -> None:
    payload: dict[str, Any] = {"title": "First task"}
    resp = client.post("/tasks", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert "id" in data
    assert data["title"] == "First task"
    assert data["description"] is None
    assert data["status"] == TaskStatus.created

    assert resp.headers["Location"].endswith(f"/tasks/{data['id']}")
    UUID(data["id"])


def test_create_task_explicit_status_and_get() -> None:
    payload: dict[str, Any] = {
        "title": "Second task",
        "description": "desc",
        "status": "in_progress",
    }
    resp = client.post("/tasks", json=payload)
    assert resp.status_code == 201
    created = resp.json()

    resp_get = client.get(f"/tasks/{created['id']}")
    assert resp_get.status_code == 200
    got = resp_get.json()
    assert got == created


def test_list_tasks_filter_and_pagination() -> None:
    created_ids: list[str] = []
    for i in range(5):
        status = "completed" if i % 2 == 0 else "created"
        r = client.post("/tasks", json={"title": f"T{i}", "status": status})
        assert r.status_code == 201
        created_ids.append(r.json()["id"])

    r_all = client.get("/tasks")
    assert r_all.status_code == 200
    all_tasks = r_all.json()
    assert len(all_tasks) >= 5

    r_completed = client.get("/tasks", params={"status": "completed"})
    assert r_completed.status_code == 200
    completed = r_completed.json()
    assert all(t["status"] == "completed" for t in completed)

    r_page = client.get("/tasks", params={"limit": 2, "offset": 1})
    assert r_page.status_code == 200
    page = r_page.json()
    assert len(page) == 2


def test_update_task_partial() -> None:
    r = client.post("/tasks", json={"title": "To update"})
    task = r.json()

    patch: dict[str, Any] = {"title": "Updated title", "status": "in_progress"}
    r_upd = client.patch(f"/tasks/{task['id']}", json=patch)
    assert r_upd.status_code == 200
    updated = r_upd.json()
    assert updated["title"] == "Updated title"
    assert updated["status"] == "in_progress"
    assert updated["description"] is None

    r_upd2 = client.patch(f"/tasks/{task['id']}", json={"description": "New desc"})
    assert r_upd2.status_code == 200
    updated2 = r_upd2.json()
    assert updated2["description"] == "New desc"
    assert updated2["title"] == "Updated title"
    assert updated2["status"] == "in_progress"


def test_delete_task_and_404s() -> None:
    r = client.post("/tasks", json={"title": "To delete", "status": "created"})
    assert r.status_code == 201
    tid = r.json()["id"]

    r_del = client.delete(f"/tasks/{tid}")
    assert r_del.status_code == 204
    assert r_del.content == b""

    r_get = client.get(f"/tasks/{tid}")
    assert r_get.status_code == 404

    r_del2 = client.delete(f"/tasks/{tid}")
    assert r_del2.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": ""},
        {"title": "x" * 201},
        {"title": "ok", "status": "wrong_status"},
    ],
)
def test_create_validation_errors(payload: dict[str, Any]) -> None:
    r = client.post("/tasks", json=payload)
    assert r.status_code == 422


def test_update_not_found_and_invalid_uuid() -> None:
    r = client.patch("/tasks/not-a-uuid", json={"title": "x"})
    assert r.status_code == 422

    r = client.patch("/tasks/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa", json={"title": "x"})
    assert r.status_code == 404
