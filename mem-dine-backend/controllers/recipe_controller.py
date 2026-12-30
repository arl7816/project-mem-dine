from flask import Blueprint

from classes.api_classes import ResponseObject, UserTokenPackage
from helpers.validate_response import validate_response
from helpers.validate_user_token import validate_user_token
from services.recipe_service import recipe_service

recipe_controller = Blueprint("recipe", __name__, url_prefix="/recipe")

# TODO: get_recipe, add_recipe, hide_recipe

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