from urllib.parse import quote

from requests import Response

from toolshop_qa.api.transport import HttpTransport


class CategoriesAPI:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def list_categories(self) -> Response:
        return self._transport.get("/categories")

    def get_category(self, category_id: str) -> Response:
        if category_id in {"", ".", ".."}:
            raise ValueError("A category ID must be a non-empty path segment")
        return self._transport.get(f"/categories/tree/{quote(category_id, safe='')}")
