from fastapi.testclient import TestClient


def test_create_internal_task_success(client: TestClient) -> None:
    resp = client.post(
        "/internal-tasks",
        json={"booking_id": "B1", "reason": "Fix payment issue", "created_by": "techop"},
    )
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["booking_id"] == "B1"
    assert body["status"] == "active"
    assert "id" in body


def test_create_internal_task_duplicate_is_blocked(client: TestClient) -> None:
    resp1 = client.post(
        "/internal-tasks",
        json={"booking_id": "B2", "reason": "Fix door lock", "created_by": "techop"},
    )
    assert resp1.status_code == 201

    resp2 = client.post(
        "/internal-tasks",
        json={"booking_id": "B2", "reason": "Fix door lock again", "created_by": "techop"},
    )
    assert resp2.status_code == 409
    assert resp2.json()["detail"]

    list_resp = client.get("/bookings/B2/internal-tasks")
    assert list_resp.status_code == 200
    tasks = list_resp.json()["tasks"]
    assert len(tasks) == 1


def test_change_internal_task_status(client: TestClient) -> None:
    created = client.post(
        "/internal-tasks",
        json={"booking_id": "B3", "reason": "Network outage", "created_by": "techop"},
    ).json()

    task_id = created["id"]
    patch_resp = client.patch(
        f"/internal-tasks/{task_id}/status",
        json={"status": "resolved"},
    )
    assert patch_resp.status_code == 200, patch_resp.text
    assert patch_resp.json()["status"] == "resolved"

    list_resp = client.get("/bookings/B3/internal-tasks")
    tasks = list_resp.json()["tasks"]
    assert len(tasks) == 1
    assert tasks[0]["status"] == "resolved"


def test_change_internal_task_status_not_found(client: TestClient) -> None:
    resp = client.patch(
        "/internal-tasks/not-exists/status",
        json={"status": "resolved"},
    )
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Internal task not found"

