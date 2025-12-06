from datetime import datetime, timedelta

import jwt
from fastapi import HTTPException, status
from server.constants.constants import (
    ALGORITHM,
)
from server.config.settings import settings

def generate_token(payload: dict, token_type: str, expires_delta: int):
    expiration_date = datetime.now() + timedelta(minutes=expires_delta)

    payload.update({"exp": expiration_date})
    payload.update({"token_type": token_type})

    access_token = jwt.encode(
        payload=payload, key=settings.JWT_SECRET_KEY, algorithm=ALGORITHM
    )
    return access_token


def decode_jwt(token: str):
    try:
        payload = jwt.decode(jwt=token, key=settings.JWT_SECRET_KEY, algorithms=ALGORITHM)
        return payload

    except jwt.exceptions.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has been expired"
        )

    except jwt.exceptions.InvalidSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token signature is invalid",
        )

    except jwt.exceptions.DecodeError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not enough segments in token",
        )