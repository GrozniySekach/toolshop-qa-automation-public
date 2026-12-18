import os
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

DEFAULT_API_BASE_URL = "https://api.practicesoftwaretesting.com"
DEFAULT_UI_BASE_URL = "https://practicesoftwaretesting.com"


@dataclass(frozen=True)
class Settings:
    api_base_url: str
    ui_base_url: str
    connect_timeout: float
    read_timeout: float

    @classmethod
    def from_env(cls, env_file: Path) -> Settings:
        load_dotenv(env_file, override=False)
        api_url = os.getenv("TOOLSHOP_API_BASE_URL", DEFAULT_API_BASE_URL).strip()
        ui_url = os.getenv("TOOLSHOP_UI_BASE_URL", DEFAULT_UI_BASE_URL).strip()
        # The Sprint 5 development UI calls this API directly on the same host.
        if (api_url, ui_url) != ("http://localhost:8091", "http://localhost:4200"):
            api_url = _base_url("TOOLSHOP_API_BASE_URL", api_url)
            ui_url = _base_url("TOOLSHOP_UI_BASE_URL", ui_url)
        return cls(
            api_base_url=api_url,
            ui_base_url=ui_url,
            connect_timeout=_timeout("TOOLSHOP_CONNECT_TIMEOUT", "5"),
            read_timeout=_timeout("TOOLSHOP_READ_TIMEOUT", "15"),
        )


def _base_url(name: str, value: str) -> str:
    message = f"{name} must be an HTTPS URL without user info, a query, or a fragment"
    try:
        url = urlsplit(value)
        _ = url.port
    except ValueError:
        raise ValueError(message) from None
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username is not None
        or "?" in value
        or "#" in value
        or "\\" in value
        or any(
            character.isspace() or ord(character) < 32 or ord(character) == 127
            for character in value
        )
    ):
        raise ValueError(message)
    return value.rstrip("/")


def _timeout(name: str, default: str) -> float:
    message = f"{name} must be a positive, finite number of seconds"
    try:
        value = float(os.getenv(name, default))
    except ValueError:
        raise ValueError(message) from None
    if not isfinite(value) or value <= 0:
        raise ValueError(message)
    return value
