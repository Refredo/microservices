from typing import Annotated

from fastapi import APIRouter, Depends, status, HTTPException
from server.logging.logger import logger
from server.schemas.UserSchema import UserCreateRequest, UserRequest
from server.schemas.TokenSchema import TokenInfo
from server.services.AuthService import AuthService
from server.dependencies.dependencies import authorize
from server.exceptions.exceptions import (
    DuplicateKeyError,
    IncorrectInputException,
    UserNotFoundException,
    IncorrectPasswordException,
    IncorrectTokenException,
)
from fastapi.security import OAuth2PasswordRequestForm

auth_router = APIRouter(prefix="/auth", tags=["Authorization & Authentication"])


@auth_router.post("/signup", response_model=TokenInfo, status_code=status.HTTP_200_OK)
async def register(
    user_info: UserCreateRequest, auth_service: Annotated[AuthService, Depends()]
) -> TokenInfo:
    logger.info("Registering user")
    try:
        token = await auth_service.register_user(user_info=user_info)
    except DuplicateKeyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    logger.info(f"New user registered successfully, username is: {user_info.username}")
    return token


@auth_router.post("/login", response_model=TokenInfo, status_code=status.HTTP_200_OK)
async def authenticate(
    user_info: UserRequest, auth_service: Annotated[AuthService, Depends()]
) -> TokenInfo:
    logger.info("Authenticating user")
    try:
        token = await auth_service.authenticate_user(user_info=user_info)
    except IncorrectInputException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except UserNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except IncorrectPasswordException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )
    logger.info("User authenticated successfully")
    return token


# TODO later add blacklisting of used Refresh tokens to Redis
@auth_router.post(
    "/refresh-token", response_model=TokenInfo, status_code=status.HTTP_200_OK
)
async def refresh_token(
    refresh_token: Annotated[str, Depends(authorize)],
    auth_service: Annotated[AuthService, Depends()],
) -> TokenInfo:
    logger.info("Refresh token request")
    try:
        token = await auth_service.refresh_token(refresh_token)
    except IncorrectTokenException as e: 
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        )
    logger.info("Token refreshed successfully")
    return token


@auth_router.post("/token", response_model=TokenInfo, status_code=status.HTTP_200_OK)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth_service: Annotated[AuthService, Depends()],
):
    logger.info("Get access token using form request")

    user_info = UserRequest(username=form_data.username, password=form_data.password)
    try:
        token = await auth_service.authenticate_user(user_info=user_info)
    except UserNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    logger.info("User authenticated through from successfully")
    return token
