from urllib.parse import quote

from requests import Response

from toolshop_qa.api.transport import HttpTransport


class BrandsAPI:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def list_brands(self) -> Response:
        return self._transport.get("/brands")

    def get_brand(self, brand_id: str) -> Response:
        if brand_id in {"", ".", ".."}:
            raise ValueError("A brand ID must be a non-empty path segment")
        return self._transport.get(f"/brands/{quote(brand_id, safe='')}")
