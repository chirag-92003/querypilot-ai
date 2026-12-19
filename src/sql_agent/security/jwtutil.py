import jwt
from datetime import datetime, timezone, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

algo = "HS256"

secret_key = os.environ.get("SECRET_KEY")


def create_token(user_id: int, role: str):

    payload = {
        "sub": str(user_id),
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }

    token = jwt.encode(payload=payload, key=secret_key, algorithm=algo)

    return token
