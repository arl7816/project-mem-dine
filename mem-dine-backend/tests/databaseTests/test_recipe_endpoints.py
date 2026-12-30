import sqlite3

import pytest

from app import app
from classes.api_classes import ResponseObject, UserTokenPackage
from controllers import recipe_controller
from database.DB import database_connection
from database.DataObjects.Recipe import Recipe


@pytest.fixture
def client(tmp_path, monkeypatch):
    database_path = tmp_path / "recipes.db"
    monkeypatch.setattr(database_connection, "database_path", str(database_path), raising=False)
    connection = sqlite3.connect(database_path)
    Recipe().create(connection)
    connection.executemany(
        """
        INSERT INTO recipe (user_id, name, description, hidden)
        VALUES (?, ?, ?, ?)
        """,
        [
            (7, "Visible recipe", "Shown to this user", False),
            (7, "Hidden recipe", "Not shown", True),
            (8, "Another user's recipe", "Not shown to this user", False),
        ],
    )
    connection.commit()
    connection.close()

    app.config["TESTING"] = True
    return app.test_client()


def test_get_recipes_returns_visible_recipes_for_authenticated_user(client, monkeypatch):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: UserTokenPackage(id=7, username="alice"),
    )

    response = client.get("/recipe/get_recipes")

    assert response.status_code == 200
    assert response.json["status"] == "success"
    assert len(response.json["data"]) == 1
    recipe = response.json["data"][0]
    assert recipe["id"] == 1
    assert recipe["user_id"] == 7
    assert recipe["name"] == "Visible recipe"
    assert recipe["description"] == "Shown to this user"
    assert recipe["created_at"]
    assert recipe["hidden"] is False


def test_get_recipes_returns_authentication_error(client, monkeypatch):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: ResponseObject.error("Not logged in", 401),
    )

    response = client.get("/recipe/get_recipes")

    assert response.status_code == 401
    assert response.json["data"]["error"] == "Not logged in"
