from typing import Annotated

from fastapi import Depends
from server.exceptions.exceptions import UserNotFoundException
from server.logging.logger import logger
from server.repositories.UserRepository import UserRepository
from server.schemas.UserSchema import UserSchema, UserUpdateRequest


class UserService:
    def __init__(self, user_repository: Annotated[UserRepository, Depends()]) -> None:
        self.user_repository = user_repository

    async def get_user_info(self, user_id: int) -> UserSchema:
        logger.info("Started get_user_info method in UserService")
        user_model = await self.user_repository.read(id=user_id)

        if user_model is None:
            raise UserNotFoundException("Such user doesn't exists")

        user = UserSchema.model_validate(user_model)
        logger.info("Finished get_user_info method in UserService")
        return user

    async def update_user_info(
        self, user_id: int, user_update_request: UserUpdateRequest
    ):
        logger.info("Started update_user_info method in UserService")

        existing_user = await self.user_repository.read(id=user_id)

        if not existing_user:
            raise UserNotFoundException("User not found")

        updated_user_model = await self.user_repository.update(
            user_id=user_id, user_info=user_update_request
        )

        updated_user = UserSchema.model_validate(updated_user_model)
        logger.info("Finished update_user_info method in UserService")
        return updated_user

    async def delete_user(self, user_id: int) -> None:
        logger.info("Started delete_user method in UserService")
        await self.user_repository.delete(user_id=user_id)
        logger.info("Finished delete_user method in UserService")
