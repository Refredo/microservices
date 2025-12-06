from typing import Annotated

from fastapi import Depends
from server.constants.constants import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    ACCESS_TOKEN_TYPE,
    REFRESH_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_TYPE,
)
from server.logging.logger import logger
from server.repositories.UserRepository import UserRepository
from server.schemas.TokenSchema import TokenInfo
from server.schemas.UserSchema import UserSchema, UserRequest, UserCreateRequest
from server.utils.jwt_utils import decode_jwt, generate_token
from server.utils.utils import hash_password, verify_password
from server.exceptions.exceptions import (
    IncorrectInputException,
    UserNotFoundException,
    IncorrectPasswordException,
    IncorrectTokenException,
)

class AuthService:
    def __init__(self, user_repository: Annotated[UserRepository, Depends()]) -> None:
        self.user_repository = user_repository

    async def register_user(self, user_info: UserCreateRequest) -> TokenInfo:
        logger.info("Started register_user method in AuthService")
        hashed_password = hash_password(user_info.password)

        new_user = UserSchema(
            name=user_info.name,
            surname=user_info.surname,
            username=user_info.username,
            hashed_password=hashed_password,
            phone_number=user_info.phone_number,
            email=user_info.email,
            group_id=user_info.group_id,
        )

        user_id = await self.user_repository.create(new_user)

        user = await self.user_repository.read(id=user_id)

        payload = {"id": user.id, "role": user.role.value}

        access_token = generate_token(
            payload=payload,
            token_type=ACCESS_TOKEN_TYPE,
            expires_delta=ACCESS_TOKEN_EXPIRE_MINUTES,
        )

        refresh_token = generate_token(
            payload=payload,
            token_type=REFRESH_TOKEN_TYPE,
            expires_delta=REFRESH_TOKEN_EXPIRE_MINUTES,
        )

        logger.info("Finished register_user method in AuthService")
        return TokenInfo(access_token=access_token, refresh_token=refresh_token)

    async def authenticate_user(self, user_info: UserRequest) -> TokenInfo:
        logger.info("Started authenticate_user method in AuthService")

        user_dict = user_info.model_dump(mode="json", exclude="password")
        fields_counter = 0

        for field_value in user_dict.values():
            if field_value is not None:
                fields_counter += 1

        if not fields_counter or fields_counter > 1:
            raise IncorrectInputException("Provide one login to authorize")

        if user_info.username is not None:
            user = await self.user_repository.read(username=user_info.username)
        elif user_info.email is not None:
            user = await self.user_repository.read(email=user_info.email)
        else:
            user = await self.user_repository.read(phone_number=user_info.phone_number)

        if user is None:
            raise UserNotFoundException("Incorrect login or password")

        if not verify_password(user_info.password, user.hashed_password):
            raise IncorrectPasswordException("Incorrect login or password")

        payload = {"id": user.id, "role": user.role.value}

        access_token = generate_token(
            payload=payload,
            token_type=ACCESS_TOKEN_TYPE,
            expires_delta=ACCESS_TOKEN_EXPIRE_MINUTES,
        )

        refresh_token = generate_token(
            payload=payload,
            token_type=REFRESH_TOKEN_TYPE,
            expires_delta=REFRESH_TOKEN_EXPIRE_MINUTES,
        )

        logger.info("Finished authenticate_user method in AuthService")
        return TokenInfo(access_token=access_token, refresh_token=refresh_token)

    async def refresh_token(self, token: str) -> TokenInfo:
        logger.info("Started refresh_token method in AuthService")

        payload = decode_jwt(token=token)

        if payload["token_type"] != REFRESH_TOKEN_TYPE:
            raise IncorrectTokenException("Incorrect token type")

        access_token = generate_token(
            payload=payload,
            token_type=ACCESS_TOKEN_TYPE,
            expires_delta=ACCESS_TOKEN_EXPIRE_MINUTES,
        )

        refresh_token = generate_token(
            payload=payload,
            token_type=REFRESH_TOKEN_TYPE,
            expires_delta=REFRESH_TOKEN_EXPIRE_MINUTES,
        )

        logger.info("Finished refresh_token method in AuthService")
        return TokenInfo(access_token=access_token, refresh_token=refresh_token)
