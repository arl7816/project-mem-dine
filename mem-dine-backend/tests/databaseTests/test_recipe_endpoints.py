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
    assert recipe["name"] == "Visible recipe"


def test_get_recipes_returns_authentication_error(client, monkeypatch):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: ResponseObject.error("Not logged in", 401),
    )

    response = client.get("/recipe/get_recipes")

    assert response.status_code == 401
    assert response.json["data"]["error"] == "Not logged in"


def test_get_recipe_serializes_validated_recipe_model(client, monkeypatch):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: UserTokenPackage(id=7, username="alice"),
    )

    response = client.get("/recipe/get_recipe/1")

    assert response.status_code == 200
    assert response.json["data"] == {
        "id": 1,
        "user_id": 7,
        "name": "Visible recipe",
        "description": "Shown to this user",
    }


def test_hide_recipe_hides_recipe_owned_by_authenticated_user(client, monkeypatch):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: UserTokenPackage(id=7, username="alice"),
    )

    response = client.post("/recipe/hide_recipe/1")

    assert response.status_code == 200
    assert response.json["data"] == {"id": 1, "hidden": True}

    connection = database_connection.connect()
    try:
        hidden = connection.execute(
            "SELECT hidden FROM recipe WHERE id = ?", (1,)
        ).fetchone()[0]
    finally:
        connection.close()
    assert hidden == 1


def test_hide_recipe_cannot_hide_another_users_recipe(client, monkeypatch):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: UserTokenPackage(id=7, username="alice"),
    )

    response = client.post("/recipe/hide_recipe/3")

    assert response.status_code == 404
    assert response.json["data"]["error"] == "Recipe not found"

    connection = database_connection.connect()
    try:
        hidden = connection.execute(
            "SELECT hidden FROM recipe WHERE id = ?", (3,)
        ).fetchone()[0]
    finally:
        connection.close()
    assert hidden == 0


def test_add_recipe_creates_recipe_for_authenticated_user(client, monkeypatch):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: UserTokenPackage(id=7, username="alice"),
    )

    response = client.post(
        "/recipe/add_recipe",
        json={"name": "New recipe"},
    )

    assert response.status_code == 201
    assert response.json["data"] == {
        "id": 4,
        "user_id": 7,
        "name": "New recipe",
        "description": None,
    }


@pytest.mark.parametrize(
    "payload",
    [None, [], {"description": "Missing name"}, {"name": 42}],
)
def test_add_recipe_rejects_invalid_json_parameters(client, monkeypatch, payload):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: UserTokenPackage(id=7, username="alice"),
    )

    response = client.post("/recipe/add_recipe", json=payload)

    assert response.status_code == 400
    assert response.json["status"] == "error"


def test_add_recipe_requires_authentication(client, monkeypatch):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: ResponseObject.error("Not logged in", 401),
    )

    response = client.post("/recipe/add_recipe", json={"name": "New recipe"})

    assert response.status_code == 401
    assert response.json["data"]["error"] == "Not logged in"


def test_add_recipe_returns_server_error_when_creation_fails(client, monkeypatch):
    monkeypatch.setattr(
        recipe_controller,
        "validate_user_token",
        lambda: UserTokenPackage(id=7, username="alice"),
    )
    monkeypatch.setattr(
        recipe_controller.recipe_service,
        "add_recipe",
        lambda **kwargs: (_ for _ in ()).throw(RuntimeError("database failure")),
    )

    response = client.post(
        "/recipe/add_recipe",
        json={"name": "New recipe"},
    )

    assert response.status_code == 500
    assert response.json["data"]["error"] == "Something went wrong"
