from flask import request
from jwt import PyJWTError

from classes.api_classes import ResponseObject, UserTokenPackage
from services.jwt_manager import check_jwt_token


def validate_user_token() -> UserTokenPackage | ResponseObject:
    token = request.cookies.get("access_token")
    if not token:
        return ResponseObject.error("Not logged in", 401)

    try:
        payload = check_jwt_token(token)
    except PyJWTError:
        return ResponseObject.error("Invalid or expired token", 401)

    if (
        not isinstance(payload, dict)
        or not payload.get("id")
        or not isinstance(payload.get("username"), str)
    ):
        return ResponseObject.error("Invalid or expired token", 401)

    try:
        user_id = int(payload["id"])
    except (TypeError, ValueError):
        return ResponseObject.error("Invalid or expired token", 401)

    return UserTokenPackage(
        id=user_id,
        username=payload["username"]
    )