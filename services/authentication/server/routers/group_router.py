from typing import Annotated, Optional

from fastapi import APIRouter, Depends, status, HTTPException
from server.dependencies.dependencies import validate_token
from server.logging.logger import logger
from server.schemas.GroupSchema import (
    GroupCreateRequest,
    GroupSchema,
    GroupUpdateRequest,
)
from server.exceptions.exceptions import GroupNotFoundException
from server.services.GroupService import GroupService


group_router = APIRouter(prefix="/group")


@group_router.post("", response_model=GroupSchema, status_code=status.HTTP_201_CREATED)
async def create_group(
    user_info: Annotated[dict, Depends(validate_token)],
    group_info: GroupCreateRequest,
    group_service: Annotated[GroupService, Depends()]
):
    logger.info("Creating new group")
    group = await group_service.create_group(user_id=user_info["id"], group_info=group_info)
    logger.info("New group created successfully")
    return group


@group_router.get(
    "/{group_id}", response_model=Optional[GroupSchema], status_code=status.HTTP_200_OK
)
async def get_group(
    user_info: Annotated[dict, Depends(validate_token)],
    group_id: int,
    group_service: Annotated[GroupService, Depends()]
):
    logger.info(f"Getting information about group with id: {group_id}")
    try:
        group = await group_service.get_group(group_id=group_id)
    except GroupNotFoundException:
        return None
    logger.info("Information retrieved successfully")
    return group


@group_router.patch("/{group_id}", response_model=GroupSchema, status_code=status.HTTP_200_OK)
async def update_group(
    user_info: Annotated[dict, Depends(validate_token)],
    group_id: int,
    group_update_request: GroupUpdateRequest,
    group_service: Annotated[GroupService, Depends()],
):
    logger.info(f"Updating group information with id: {group_id}")
    try:
        updated_group = await group_service.update_group(
            group_id=group_id, group_update_request=group_update_request
        )
    except GroupNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(e)
        )
    logger.info("Group information updated successfully")
    return updated_group


@group_router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_group(
    user_info: Annotated[dict, Depends(validate_token)],
    group_id: int,
    group_service: Annotated[GroupService, Depends()],
):
    logger.info(f"Deleting group with id: {group_id}")
    await group_service.delete_group(user_id=user_info["id"], group_id=group_id)
    logger.info("Group deleted successfully")
    return
