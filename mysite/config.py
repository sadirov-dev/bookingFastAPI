import os
from pathlib import Path

from dotenv import load_dotenv

# Load the local file independently of the working directory.
# A deployment's injected environment always takes precedence.
load_dotenv(Path(__file__).with_name(".env"), override=False)


def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value or not value.strip():
        raise RuntimeError(f"Set {name} in the environment or mysite/.env")
    return value


SECRET_KEY = required_env("SECRET_KEY")
if len(SECRET_KEY.encode("utf-8")) < 32:
    raise RuntimeError("SECRET_KEY must be at least 32 bytes")

ALGORITHM = "HS256"
ACCESS_TOKEN_LIFETIME = 30
REFRESH_TOKEN_LIFETIME = 4
