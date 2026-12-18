from http import HTTPStatus
from urllib.parse import quote

import pytest
from playwright.sync_api import Page, expect

from tests.api.assertions import expect_json
from tests.ui.navigation import open_toolshop_page
from tests.ui.product_heading import read_product_heading
from toolshop_qa.api.products import ProductsAPI
from toolshop_qa.schemas.products import PaginatedProductResponse
from toolshop_qa.settings import Settings


def test_available_api_product_matches_its_ui_card(
    products_api: ProductsAPI, page: Page, settings: Settings
) -> None:
    response = products_api.list_products(page=1)
    catalog = expect_json(response, HTTPStatus.OK, PaginatedProductResponse)
    if not catalog.data:
        pytest.fail("The demo catalog must contain at least one product", pytrace=False)

    product = next(
        (item for item in catalog.data if item.in_stock and item.id.strip() and item.name.strip()),
        None,
    )
    if product is None:
        pytest.skip("The first catalog page has no in-stock product with a non-empty ID and name")

    product_url = f"{settings.ui_base_url}/product/{quote(product.id, safe='')}"
    open_toolshop_page(page, product_url)
    expect(page).to_have_url(product_url)
    names_match = read_product_heading(page) == " ".join(product.name.split())
    assert names_match, "The product name differs between the Products API and the UI detail page"
