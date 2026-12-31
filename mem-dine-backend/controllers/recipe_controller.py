from flask import Blueprint, request
from pydantic import ValidationError

from classes.api_classes import RecipeParameters, ResponseObject, UserTokenPackage
from helpers.validate_response import validate_response
from helpers.validate_user_token import validate_user_token
from services.recipe_service import recipe_service

recipe_controller = Blueprint("recipe", __name__, url_prefix="/recipe")

# TODO: add_recipe

@recipe_controller.route("/get_recipes", methods=["GET"])
@validate_response
def get_recipes():
    try:
        user_payload: UserTokenPackage | ResponseObject = validate_user_token()

        if isinstance(user_payload, ResponseObject):
            return user_payload

        recipes = recipe_service.get_recipes(user_payload.id)
        return ResponseObject.success(recipes)
    except Exception:
        return ResponseObject.error("Something went wrong")

@recipe_controller.route("/get_recipe/<int:id>", methods=["GET"])
@validate_response
def get_recipe(id: int):
    try:
        user_payload: UserTokenPackage | ResponseObject = validate_user_token()
        
        if isinstance(user_payload, ResponseObject):
            return user_payload

        recipe = recipe_service.get_recipe(id=id, user_id=user_payload.id)
        return ResponseObject.success(recipe.model_dump())
    except Exception:
        return ResponseObject.error("Something went wrong")

@recipe_controller.route("/hide_recipe/<int:id>", methods=["POST"])
@validate_response
def hide_recipe(id: int):
    try:

        user_payload: UserTokenPackage | ResponseObject = validate_user_token()

        if isinstance(user_payload, ResponseObject):
            return user_payload

        hidden = recipe_service.hide_recipe(id=id, user_id=user_payload.id)
        if not hidden:
            return ResponseObject.error("Recipe not found", 404)

        return ResponseObject.success({"id": id, "hidden": True})
    except Exception:
        return ResponseObject.error("Something went wrong")

@recipe_controller.route("/add_recipe", methods=["POST"])
@validate_response
def add_recipe():
    try:
        user_payload: UserTokenPackage | ResponseObject = validate_user_token()

        if isinstance(user_payload, ResponseObject):
            return user_payload

        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return ResponseObject.error("A JSON object is required", 400)

        try:
            recipe_parameters = RecipeParameters.model_validate(payload)
        except ValidationError as error:
            return ResponseObject.error(str(error), 400)

        recipe = recipe_service.add_recipe(
            user_id=user_payload.id,
            recipe_parameters=recipe_parameters,
        )
        return ResponseObject.success(recipe.model_dump(), status_code=201)
    except Exception:
        return ResponseObject.error("Something went wrong", 500)