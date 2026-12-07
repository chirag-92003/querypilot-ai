import jwt
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from .jwtutil import secret_key, algo

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:

    try:
        user = jwt.decode(token, secret_key, algorithms=[algo])

        user_id = user.get("sub")
        role = user.get("role")

        if user_id is None or role is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="no user found or unauthorized")

        return {
            "user_id": int(user_id),
            "access_role": role
        }

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")

    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


def require_role(*allowed_roles):

    def get_role(current_user: dict = Depends(get_current_user)):

        if current_user["access_role"] not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="you dont have permission to access this resource")

        return current_user

    return get_role
