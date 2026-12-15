"""Request journeys through the todo app."""

from app.database import Todo, TodoList


def test_register_create_list_add_todo_logout_login_verify(client, db_session):
    """Test complete user journey: register -> add list -> add todo -> logout -> login -> verify."""
    # Register
    response = client.post(
        "/auth/register",
        data={
            "email": "journey@example.com",
            "password": "journey123",
            "confirm_password": "journey123",
        },
    )
    assert response.status_code == 200
    assert "session_id" in client.cookies

    # Create list
    response = client.post(
        "/api/lists",
        data={
            "name": "Journey List",
            "description": "Test journey",
            "color": "#10b981",
        },
    )
    assert response.status_code == 200

    # Get the created list
    created_list = db_session.query(TodoList).filter(TodoList.name == "Journey List").first()
    assert created_list is not None

    # Add todo
    response = client.post(
        "/api/todos",
        data={
            "list_id": created_list.id,
            "title": "Journey Todo",
        },
    )
    assert response.status_code == 200

    # Logout
    response = client.post("/auth/logout")
    assert response.status_code == 200

    # Login again
    response = client.post(
        "/auth/login",
        data={
            "email": "journey@example.com",
            "password": "journey123",
        },
    )
    assert response.status_code == 200

    # Verify data persisted
    response = client.get(f"/api/lists/{created_list.id}")
    assert response.status_code == 200
    assert b"Journey List" in response.content
    assert b"Journey Todo" in response.content


def test_protected_route_redirect_with_next(client, test_user, db_session):
    """Test that protected routes redirect to login with next parameter."""
    # Create a list for the user
    todo_list = TodoList(
        user_id=test_user.id,
        name="Protected List",
        position=0,
    )
    db_session.add(todo_list)
    db_session.commit()

    # Try to access without authentication
    response = client.get(f"/app/lists/{todo_list.id}", follow_redirects=False)
    assert response.status_code == 302
    assert f"/login?next=/app/lists/{todo_list.id}" in response.headers["location"]


def test_todo_search_filters_correctly(authenticated_client, test_list, db_session):
    """Test that search filters todos correctly."""
    # Create todos with different titles
    todos_data = [
        "Buy groceries",
        "Buy new laptop",
        "Call mom",
        "Send email to boss",
        "Buy birthday gift",
    ]
    for i, title in enumerate(todos_data):
        todo = Todo(list_id=test_list.id, title=title, position=i)
        db_session.add(todo)
    db_session.commit()

    # Search for "buy"
    response = authenticated_client.get(
        f"/api/todos/search?list_id={test_list.id}&q=buy"
    )
    assert response.status_code == 200

    # Should find 3 todos with "buy" in title
    content = response.content.decode()
    assert "Buy groceries" in content
    assert "Buy new laptop" in content
    assert "Buy birthday gift" in content
    assert "Call mom" not in content
    assert "Send email" not in content
