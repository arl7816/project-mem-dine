from typing import List
from database.DataObjects.DataObject import DataBaseObject
from sqlite3 import Connection
from dataclasses import dataclass
from datetime import datetime
from classes.api_classes import RecipeParameters

@dataclass(frozen=True, slots=True)
class RecipePackage:
    id: int
    user_id: int
    name: str
    description: str | None
    created_at: datetime
    hidden: bool

@dataclass(frozen=True, slots=True)
class RecipePackageSmall:
    id: int
    name: str

class RecipeFullPackage(RecipeParameters):
    id: int
    user_id: int


class Recipe(DataBaseObject):
    def __init__(self):
        super().__init__()

    def _package_factory(self, row: tuple) -> RecipePackage:
        return RecipePackage(
            id=row[0],
            user_id=row[1],
            name=row[2],
            description=row[3],
            created_at=datetime.fromisoformat(row[4]),
            hidden=bool(row[5])
        )

    def _small_package_factory(self, row: tuple) -> RecipePackage:
        return RecipePackageSmall(
            id=row[0],
            name=row[1],
        )

    def _full_package_factory(self, row: tuple) -> RecipeFullPackage:
        return RecipeFullPackage(
            id=row[0],
            user_id=row[1],
            name=row[2],
            description=row[3]
        )

    def create(self, con: Connection) -> bool:
        con.cursor().execute("""
            CREATE TABLE IF NOT EXISTS recipe(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                name TEXT NOT NULL,
                description TEXT,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                hidden BOOLEAN DEFAULT FALSE
            )
        """)
        return True

    def get_recipes(self, *, con: Connection, user_id:  int) -> List[RecipePackageSmall]:
        rows = con.execute(
            """
            SELECT id, name
            FROM recipe
            WHERE user_id = ? AND hidden = FALSE
            ORDER BY name
            """,
            (user_id,),
        ).fetchall()
        return [self._small_package_factory(row) for row in rows]
    
    def get_recipe(self, *, con: Connection, id: int, user_id: int) -> RecipeFullPackage:
        row = con.execute(
            """
                SELECT id, user_id, name, description
                FROM recipe
                WHERE id = ? AND hidden = FALSE AND user_id = ?
                LIMIT 1
            """,
            (id, user_id, ),
        ).fetchone()
        return self._full_package_factory(row)

    def hide_recipe(self, *, con: Connection, id: int, user_id: int) -> bool:
        cursor = con.execute(
            """
                UPDATE recipe
                SET hidden = TRUE
                WHERE id = ? AND user_id = ?
            """,
            (id, user_id),
        )
        con.commit()
        return cursor.rowcount > 0

    def add_recipe(
        self,
        *,
        con: Connection,
        user_id: int,
        recipe_parameters: RecipeParameters,
    ) -> RecipeFullPackage:
        cursor = con.execute(
            """
                INSERT INTO recipe (user_id, name, description)
                VALUES (?, ?, ?)
            """,
            (
                user_id,
                recipe_parameters.name,
                recipe_parameters.description,
            ),
        )
        recipe_id = cursor.lastrowid
        if recipe_id is None:
            raise RuntimeError("Recipe insert did not return an ID")

        con.commit()
        return RecipeFullPackage(
            id=recipe_id,
            user_id=user_id,
            name=recipe_parameters.name,
            description=recipe_parameters.description,
        )
    