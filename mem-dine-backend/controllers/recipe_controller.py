from flask import Blueprint

from classes.api_classes import ResponseObject, UserTokenPackage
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
        return ResponseObject.success(recipe)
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