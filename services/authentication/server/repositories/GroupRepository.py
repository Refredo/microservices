from typing import Annotated, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from server.repositories.AbstractRepository import AbstractRepository
from server.models.GroupModel import Group
from server.schemas.GroupSchema import GroupUpdateRequest, GroupCreateRequest
from server.exceptions.exceptions import GroupNotFoundException
from server.logging.logger import logger
from sqlalchemy import select, delete, update, and_
from fastapi import Depends
from server.config.database import get_session
import sqlalchemy


class GroupRepository(AbstractRepository):
    def __init__(self, session: Annotated[AsyncSession, Depends(get_session)]) -> None:
        self.session = session

    async def create(self, group_info: GroupCreateRequest) -> int:
        logger.info("Inserting new group into database")

        group = Group(**group_info.model_dump())

        self.session.add(group)
        await self.session.commit()
        await self.session.refresh(group)

        logger.info("New group inserted in database successfully")
        return group.id

    async def read(self, **kwargs) -> Optional[Group]:
        logger.info("Reading group from database by condition")

        if not kwargs:
            raise ValueError("Provide at least one condition")

        conditions = []

        for field_name, field_value in kwargs.items():
            if not hasattr(Group, field_name):
                raise ValueError(f"Field {field_name} doesn't exists in Group model")

            condition = getattr(Group, field_name) == field_value
            conditions.append(condition)

        if conditions:
            response = await self.session.execute(
                select(Group).where(and_(*conditions))
            )

        group = response.scalar_one_or_none()

        logger.info("Group info retrieved from database successfully")
        return group

    async def read_all(self):
        pass

    async def update(self, group_id: int, group_info: GroupUpdateRequest) -> Group:
        logger.info("Updating group_info in database")

        group_dict = group_info.model_dump(mode="json", exclude_none=True)

        await self.session.execute(
            update(Group).where(Group.id == group_id).values(**group_dict)
        )
        await self.session.commit()

        logger.info("Group info updated successfully")

        response = await self.session.execute(select(Group).where(Group.id == group_id))

        group = response.scalar_one_or_none()
        if group is None:
            raise GroupNotFoundException(
                f"Group with id {group_id} not found after update"
            )
        return group

    async def delete(self, group_id: int) -> None:
        logger.info("Deleting group from database")
        await self.session.execute(delete(Group).where(Group.id == group_id))
        await self.session.commit()
        logger.info("Group deleted successfully")
        return
