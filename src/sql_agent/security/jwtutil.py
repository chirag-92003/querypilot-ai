import jwt
from datetime import datetime, timezone, timedelta

secret_key = "oiafoafoa"
algo = "HS256"

def create_token(user_id:int, role:str):

    payload = {
        'sub':str(user_id),
        'role': role,
        'exp': datetime.now(timezone.utc) + timedelta(minutes=30)
    }

    token = jwt.encode(payload=payload, key=secret_key, algorithm=algo)

    return token



