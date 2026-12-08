from collections.abc import Mapping

from requests import Response, Session

from toolshop_qa.settings import Settings


class HttpTransport:
    def __init__(self, session: Session, settings: Settings) -> None:
        self._session = session
        self._base_url = settings.api_base_url
        self._timeout = (settings.connect_timeout, settings.read_timeout)

    def get(self, path: str, *, params: Mapping[str, str | int | None] | None = None) -> Response:
        return self._session.get(
            f"{self._base_url}/{path.lstrip('/')}",
            headers={"Accept": "application/json"},
            params=params,
            timeout=self._timeout,
            verify=True,
            allow_redirects=False,
        )
