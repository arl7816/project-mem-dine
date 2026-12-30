from typing import List
from database.DataObjects.DataObject import DataBaseObject
from sqlite3 import Connection
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True, slots=True)
class RecipePackage:
    id: int
    user_id: int
    name: str
    description: str | None
    created_at: datetime
    hidden: bool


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

    def get_recipes(self, *, con: Connection, user_id:  int) -> List[RecipePackage]:
        rows = con.execute(
            """
            SELECT id, user_id, name, description, created_at, hidden
            FROM recipe
            WHERE user_id = ? AND hidden = FALSE
            ORDER BY name
            """,
            (user_id,),
        ).fetchall()
        return [self._package_factory(row) for row in rows]
    

    