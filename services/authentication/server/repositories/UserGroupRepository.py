from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio.session import AsyncSession
from server.config.database import get_session
from server.models.UserGroupModel import UserGroup
from server.logging.logger import logger
from sqlalchemy import and_, delete


class UserGroupRepository:
    def __init__(self, session: Annotated[AsyncSession, Depends(get_session)]) -> None:
        self.session = session

    async def add_user(
        self, user_id: int, group_id: int, is_moderator: bool = False
    ) -> None:
        logger.info(
            f"Adding new relationship, user_id: {user_id}, group_id: {group_id}, is_moderator: {is_moderator}"
        )
        user_group = UserGroup(
            user_id=user_id, group_id=group_id, is_moderator=is_moderator
        )

        self.session.add(user_group)
        await self.session.commit()
        logger.info("New relationship created in database successfully")
        return

    async def delete_user(self, user_id: int, group_id: int) -> None:
        logger.info(
            f"Deleting relationship between user {user_id} and group {group_id}"
        )
        await self.session.execute(
            delete(UserGroup).where(
                and_(UserGroup.user_id == user_id, UserGroup.group_id == group_id)
            )
        )
        await self.session.commit()
        logger.info("References deleted successfully")
