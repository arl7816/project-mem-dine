from database.DataObjects.Recipe import (
    Recipe,
    RecipeFullPackage,
    RecipePackageSmall,
)
from classes.api_classes import RecipeParameters
from database.DB import database_connection


class RecipeService:
    def __init__(self):
        self.recipe = Recipe()

    def get_recipes(self, user_id: int) -> list[RecipePackageSmall]:
        connection = database_connection.connect()
        try:
            return self.recipe.get_recipes(
                con=connection, user_id=user_id
            )
        finally:
            connection.close()

    def get_recipe(self, id: int, user_id: int) -> RecipeFullPackage:
        connection = database_connection.connect()
        try:
            return self.recipe.get_recipe(
                con=connection, user_id=user_id, id=id
            )
        finally:
            connection.close()

    def hide_recipe(self, id: int, user_id: int) -> bool:
        connection = database_connection.connect()
        try:
            return self.recipe.hide_recipe(
                con=connection, user_id=user_id, id=id
            )
        finally:
            connection.close()

    def add_recipe(
        self, user_id: int, recipe_parameters: RecipeParameters
    ) -> RecipeFullPackage:
        connection = database_connection.connect()
        try:
            return self.recipe.add_recipe(
                con=connection,
                user_id=user_id,
                recipe_parameters=recipe_parameters,
            )
        finally:
            connection.close()


recipe_service = RecipeService()