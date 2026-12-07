from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
from fastapi.concurrency import run_in_threadpool

password_hash = PasswordHash.recommended()


def _hash_password_sync(password: str) -> str:
    return password_hash.hash(password)


def _verify_password_sync(plain_password: str, hashed_password: str) -> bool:
    try:
        return password_hash.verify(plain_password, hashed_password)
    except UnknownHashError:
        return False

async def hash_password(password: str) -> str:
    return await run_in_threadpool(_hash_password_sync, password)


async def verify_password(plain_password: str, hashed_password: str) -> bool:
    return await run_in_threadpool(_verify_password_sync, plain_password, hashed_password)