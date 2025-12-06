from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from server.dependencies.dependencies import validate_token
from server.exceptions.exceptions import DuplicateKeyError, UserNotFoundException
from server.logging.logger import logger
from server.schemas.UserSchema import UserSchema, UserUpdateRequest
from server.services.UserService import UserService

user_router = APIRouter(prefix="/user")


@user_router.get(
    "/me", response_model=Optional[UserSchema], status_code=status.HTTP_200_OK
)
async def get_user_info(
    user_info: Annotated[dict, Depends(validate_token)],
    user_service: Annotated[UserService, Depends()],
):
    # TODO think about better logic of what to do when user was deleted but token still available
    logger.info("Getting user information")
    try:
        user = await user_service.get_user_info(user_id=user_info["id"])
    except UserNotFoundException:
        return None
    logger.info("User information retrieved successfully")
    return user


@user_router.patch("/me", response_model=UserSchema, status_code=status.HTTP_200_OK)
async def update_user_info(
    user_info: Annotated[dict, Depends(validate_token)],
    user_update_request: UserUpdateRequest,
    user_service: Annotated[UserService, Depends()],
):
    logger.info("Updating user information")
    try:
        updated_user = await user_service.update_user_info(
            user_id=user_info["id"], user_update_request=user_update_request
        )
    except UserNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DuplicateKeyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    logger.info("User information updated successfully")
    return updated_user


@user_router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_info: Annotated[dict, Depends(validate_token)],
    user_service: Annotated[UserService, Depends()],
):
    logger.info("Deleting user")
    await user_service.delete_user(user_id=user_info["id"])
    logger.info("User deleted successfully")


@user_router.get("/{user_id}")
async def get_user(
    user_id: int,
    user_info: Annotated[dict, Depends(validate_token)],
    user_service: Annotated[UserService, Depends()],
):
    logger.info("Getting information about user")
    # TODO continue work on this part and impementing this endpoint
    logger.info("Information retrieved successfully")
