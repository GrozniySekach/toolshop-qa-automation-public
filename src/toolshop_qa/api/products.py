from urllib.parse import quote

from requests import Response

from toolshop_qa.api.transport import HttpTransport


class ProductsAPI:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def list_products(
        self,
        *,
        page: int | None = None,
        by_brand: str | None = None,
        by_category: str | None = None,
        sort: str | None = None,
        between: str | None = None,
    ) -> Response:
        return self._transport.get(
            "/products",
            params={
                "page": page,
                "by_brand": by_brand,
                "by_category": by_category,
                "sort": sort,
                "between": between,
            },
        )

    def search_products(self, query: str, *, page: int | None = None) -> Response:
        return self._transport.get("/products/search", params={"q": query, "page": page})

    def get_product(self, product_id: str) -> Response:
        if product_id in {"", ".", ".."}:
            raise ValueError("A product ID must be a non-empty path segment")
        return self._transport.get(f"/products/{quote(product_id, safe='')}")
