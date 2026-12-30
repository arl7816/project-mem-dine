from database.DataObjects.Recipe import Recipe, RecipePackage
from database.DB import database_connection


class RecipeService:
    def __init__(self):
        self.recipe = Recipe()

    def get_recipes(self, user_id: int) -> list[RecipePackage]:
        connection = database_connection.connect()
        try:
            return self.recipe.get_recipes(
                con=connection, user_id=user_id
            )
        finally:
            connection.close()


recipe_service = RecipeService()