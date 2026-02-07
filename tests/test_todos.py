"""Tests cho Todos (Cấp 1-8)."""

from datetime import date, timedelta


# ==================== CRUD ====================

def test_create_todo_success(client, auth_headers):
    resp = client.post(
        "/api/v1/todos",
        json={"title": "Buy milk"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Buy milk"
    assert data["is_done"] is False


def test_create_todo_validation_fail(client, auth_headers):
    # title quá ngắn (< 3 ký tự)
    resp = client.post(
        "/api/v1/todos",
        json={"title": "ab"},
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_create_todo_unauthorized(client):
    resp = client.post("/api/v1/todos", json={"title": "Buy milk"})
    assert resp.status_code == 401


def test_get_todo_not_found(client, auth_headers):
    resp = client.get("/api/v1/todos/999", headers=auth_headers)
    assert resp.status_code == 404


def test_list_todos(client, auth_headers):
    client.post("/api/v1/todos", json={"title": "Task 1"}, headers=auth_headers)
    client.post("/api/v1/todos", json={"title": "Task 2"}, headers=auth_headers)
    resp = client.get("/api/v1/todos", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_update_todo(client, auth_headers):
    create = client.post(
        "/api/v1/todos", json={"title": "Old title"}, headers=auth_headers
    )
    todo_id = create.json()["id"]
    resp = client.put(
        f"/api/v1/todos/{todo_id}",
        json={"title": "New title", "is_done": True},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "New title"
    assert resp.json()["is_done"] is True


def test_patch_todo(client, auth_headers):
    create = client.post(
        "/api/v1/todos", json={"title": "Patch me"}, headers=auth_headers
    )
    todo_id = create.json()["id"]
    resp = client.patch(
        f"/api/v1/todos/{todo_id}",
        json={"is_done": True},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["is_done"] is True


def test_delete_todo_soft(client, auth_headers):
    create = client.post(
        "/api/v1/todos", json={"title": "Delete me"}, headers=auth_headers
    )
    todo_id = create.json()["id"]
    resp = client.delete(f"/api/v1/todos/{todo_id}", headers=auth_headers)
    assert resp.status_code == 204
    # Không tìm thấy nữa (soft delete)
    resp = client.get(f"/api/v1/todos/{todo_id}", headers=auth_headers)
    assert resp.status_code == 404


def test_complete_todo(client, auth_headers):
    create = client.post(
        "/api/v1/todos", json={"title": "Complete me"}, headers=auth_headers
    )
    todo_id = create.json()["id"]
    resp = client.post(f"/api/v1/todos/{todo_id}/complete", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["is_done"] is True


# ==================== Filter / Search / Pagination ====================

def test_filter_is_done(client, auth_headers):
    client.post("/api/v1/todos", json={"title": "Not done"}, headers=auth_headers)
    c = client.post("/api/v1/todos", json={"title": "Done task"}, headers=auth_headers)
    client.post(f"/api/v1/todos/{c.json()['id']}/complete", headers=auth_headers)

    resp = client.get("/api/v1/todos?is_done=true", headers=auth_headers)
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["is_done"] is True


def test_search_by_keyword(client, auth_headers):
    client.post("/api/v1/todos", json={"title": "Buy groceries"}, headers=auth_headers)
    client.post("/api/v1/todos", json={"title": "Read a book"}, headers=auth_headers)

    resp = client.get("/api/v1/todos?q=groceries", headers=auth_headers)
    assert resp.json()["total"] == 1


def test_pagination(client, auth_headers):
    for i in range(15):
        client.post(
            "/api/v1/todos", json={"title": f"Task {i}"}, headers=auth_headers
        )
    resp = client.get("/api/v1/todos?limit=5&offset=0", headers=auth_headers)
    data = resp.json()
    assert data["total"] == 15
    assert len(data["items"]) == 5
    assert data["limit"] == 5
    assert data["offset"] == 0


# ==================== Tags (Cấp 6) ====================

def test_create_todo_with_tags(client, auth_headers):
    resp = client.post(
        "/api/v1/todos",
        json={"title": "Tagged task", "tags": ["urgent", "work"]},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    tags = [t["name"] for t in resp.json()["tags"]]
    assert "urgent" in tags
    assert "work" in tags


# ==================== Due date / Overdue / Today (Cấp 6) ====================

def test_overdue_todos(client, auth_headers):
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    client.post(
        "/api/v1/todos",
        json={"title": "Overdue task", "due_date": yesterday},
        headers=auth_headers,
    )
    resp = client.get("/api/v1/todos/overdue", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_today_todos(client, auth_headers):
    today = date.today().isoformat()
    client.post(
        "/api/v1/todos",
        json={"title": "Today task", "due_date": today},
        headers=auth_headers,
    )
    resp = client.get("/api/v1/todos/today", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1


# ==================== Isolation giữa users (Cấp 5) ====================

def test_user_isolation(client):
    # User A
    client.post(
        "/api/v1/auth/register",
        json={"email": "a@test.com", "password": "password123"},
    )
    token_a = client.post(
        "/api/v1/auth/login",
        json={"email": "a@test.com", "password": "password123"},
    ).json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # User B
    client.post(
        "/api/v1/auth/register",
        json={"email": "b@test.com", "password": "password123"},
    )
    token_b = client.post(
        "/api/v1/auth/login",
        json={"email": "b@test.com", "password": "password123"},
    ).json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # A tạo todo
    create = client.post(
        "/api/v1/todos", json={"title": "A's task"}, headers=headers_a
    )
    todo_id = create.json()["id"]

    # B không thấy todo của A
    resp = client.get(f"/api/v1/todos/{todo_id}", headers=headers_b)
    assert resp.status_code == 404

    # B không xóa được todo của A
    resp = client.delete(f"/api/v1/todos/{todo_id}", headers=headers_b)
    assert resp.status_code == 404
