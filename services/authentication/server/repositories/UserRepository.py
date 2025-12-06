from datetime import datetime
from typing import Annotated, Optional

from asyncpg.exceptions import UniqueViolationError
from fastapi import Depends
from server.config.database import get_session
from server.exceptions.exceptions import DuplicateKeyError
from server.logging.logger import logger
from server.models.UserModel import User
from server.repositories.AbstractRepository import AbstractRepository
from server.schemas.UserSchema import UserSchema, UserUpdateRequest
from server.exceptions.exceptions import UserNotFoundException
from sqlalchemy import and_, delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
import sqlalchemy


class UserRepository(AbstractRepository):
    def __init__(self, session: Annotated[AsyncSession, Depends(get_session)]) -> None:
        self.session = session

    async def create(self, user: UserSchema) -> int:
        try:
            logger.info("Inserting new user in database")
            new_user = User(**user.model_dump())
            self.session.add(new_user)
            await self.session.commit()
            await self.session.refresh(new_user)
            logger.info("New user inserted sucessfully")
            return new_user.id

        except IntegrityError as e:
            await self.session.rollback()

            if isinstance(e.orig.__cause__, UniqueViolationError):
                error_message = str(e.orig).split("DETAIL: ")[1]
                raise DuplicateKeyError(error_message)

    async def read(self, **kwargs) -> Optional[User]:
        logger.info("Querying user from database")

        if not kwargs:
            raise ValueError("at least one condition should be provided")

        conditions = []

        for field_name, field_value in kwargs.items():
            if not hasattr(User, field_name):
                raise ValueError(
                    f"Column name '{field_name}' doesn't exists in User model"
                )

            condition = getattr(User, field_name) == field_value
            conditions.append(condition)

        if conditions:
            response = await self.session.execute(select(User).where(and_(*conditions)))

        user = response.scalar_one_or_none()
        logger.info("User retrieved from database successfully")
        return user

    async def read_all(self):
        pass

    async def update(self, user_id: int, user_info: UserUpdateRequest) -> User:
        try:
            logger.info(f"Updating user in database with id: {user_id}")

            user_info_dict = user_info.model_dump(mode="json", exclude_none=True)
            user_info_dict["modified_at"] = datetime.now()

            await self.session.execute(
                sqlalchemy.update(User)
                .where(User.id == user_id)
                .values(**user_info_dict)
            )
            await self.session.commit()

            logger.info("User updated in database successfully")
            response = await self.session.execute(
                select(User).where(User.id == user_id)
            )

            updated_user = response.scalar_one_or_none()
            if updated_user is None:
                raise UserNotFoundException(
                    f"User with id {user_id} not found after update"
                )

            return updated_user
        except IntegrityError as e:
            if isinstance(e.orig.__cause__, UniqueViolationError):
                error_message = str(e.orig).split("DETAIL: ")[1]
                logger.error(f"{error_message =}")
                raise DuplicateKeyError(error_message)

    async def delete(self, user_id: int) -> None:
        try:
            logger.info(f"Deleting user from database with id '{user_id}'")
            await self.session.execute(delete(User).where(User.id == user_id))
            await self.session.commit()
            logger.info("User deleted from database")
        except Exception as e:
            logger.error(f"Error while trying to delete user from database: {e}")
            await self.session.rollback()
