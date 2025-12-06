from typing import Annotated

from server.schemas.GroupSchema import (
    GroupCreateRequest,
    GroupSchema,
    GroupUpdateRequest,
)
from server.repositories.GroupRepository import GroupRepository
from server.repositories.UserGroupRepository import UserGroupRepository
from server.exceptions.exceptions import GroupNotFoundException
from fastapi import Depends
from server.logging.logger import logger


class GroupService:
    def __init__(
        self,
        group_repository: Annotated[GroupRepository, Depends()],
        user_group_repository: Annotated[UserGroupRepository, Depends()],
    ) -> None:
        self.group_repository = group_repository
        self.user_group_repository = user_group_repository

    async def create_group(
        self, user_id: int, group_info: GroupCreateRequest
    ) -> GroupSchema:
        logger.info("Started create_group method in GroupService")

        group_id = await self.group_repository.create(group_info=group_info)

        logger.info("Linking user to created by him group")
        await self.user_group_repository.add_user(
            user_id=user_id, group_id=group_id, is_moderator=True
        )

        group_model = await self.group_repository.read(id=group_id)

        group = GroupSchema.model_validate(group_model)

        # TODO continue implementing service to work with Group, also created many-to-many relationshipt between user and group, so need work on that
        logger.info("Finished create_group method in GroupService")
        return group

    async def get_group(self, group_id: int) -> GroupSchema:
        logger.info("Started get_group method in GroupService")

        group_model = await self.group_repository.read(id=group_id)

        if group_model is None:
            raise GroupNotFoundException("Such group doesn't exist")

        group = GroupSchema.model_validate(group_model)

        logger.info("Finished get_group method in GroupService")
        return group

    async def update_group(
        self, group_id: int, group_update_request: GroupUpdateRequest
    ) -> GroupSchema:
        logger.info("Started update_group method in GroupService")

        existing_group = await self.group_repository.read(id=group_id)

        if not existing_group:
            raise GroupNotFoundException("Group not found")

        updated_group = await self.group_repository.update(
            group_id=group_id, group_info=group_update_request
        )

        logger.info("Finished update_group method in GroupService")
        return updated_group

    async def delete_group(self, user_id: int, group_id: int) -> None:
        logger.info("Started delete_group method in GroupService")
        await self.user_group_repository.delete_user(user_id=user_id, group_id=group_id)
        await self.group_repository.delete(group_id=group_id)
        logger.info("Finished delete_group method in GroupService")
        return
