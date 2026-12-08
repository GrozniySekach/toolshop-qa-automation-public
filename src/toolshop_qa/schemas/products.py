from pydantic import BaseModel, ConfigDict, FiniteFloat


class ProductRelation(BaseModel):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True)

    id: str


class ProductResponse(BaseModel):
    """Product properties used in the read-only contract tests."""

    model_config = ConfigDict(strict=True, hide_input_in_errors=True)

    id: str
    name: str
    price: FiniteFloat
    # Omitted stock status does not establish that the product is available.
    in_stock: bool = False
    brand: ProductRelation | None = None
    category: ProductRelation | None = None


class PaginatedProductResponse(BaseModel):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True)

    current_page: int
    data: list[ProductResponse]
    last_page: int
    per_page: int
    total: int


class ItemNotFoundResponse(BaseModel):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True)

    message: str
