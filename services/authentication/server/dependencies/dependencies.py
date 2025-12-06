from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from typing import Annotated
from server.constants.constants import ACCESS_TOKEN_TYPE
from server.utils.jwt_utils import decode_jwt

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def authorize(token: Annotated[str, Depends(oauth2_scheme)]):
    return token


def validate_token(token: Annotated[str, Depends(authorize)]):
    
    payload = decode_jwt(token)
    
    if payload["token_type"] != ACCESS_TOKEN_TYPE:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect token type")
    
    return payload