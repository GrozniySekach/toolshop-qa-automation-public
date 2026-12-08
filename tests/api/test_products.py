from http import HTTPStatus
from typing import Literal

import allure
import pytest

from tests.api.assertions import expect_json
from toolshop_qa.api.products import ProductsAPI
from toolshop_qa.schemas.products import (
    ItemNotFoundResponse,
    PaginatedProductResponse,
    ProductResponse,
)

pytestmark = [pytest.mark.api, allure.feature("Products")]

# The all-zero ULID is a sentinel outside the demo catalog's generated IDs.
MISSING_PRODUCT_ID = "00000000000000000000000000"


@pytest.fixture
def catalog_page(products_api: ProductsAPI) -> PaginatedProductResponse:
    with allure.step("Read the first page of the demo catalog"):
        page = expect_json(
            products_api.list_products(page=1), HTTPStatus.OK, PaginatedProductResponse
        )
        if not page.data:
            pytest.fail("The demo catalog must contain at least one product", pytrace=False)
        return page


@allure.title("List products with pagination")
def test_list_products(products_api: ProductsAPI) -> None:
    with allure.step("Validate the paginated products response"):
        page = expect_json(products_api.list_products(), HTTPStatus.OK, PaginatedProductResponse)
        assert 1 <= page.current_page <= page.last_page, "Page is outside the pagination range"
        item_count = len(page.data)
        assert 0 < item_count <= min(page.per_page, page.total), "Inconsistent page size"
        products_are_identifiable = all(
            product.id.strip() and product.name.strip() for product in page.data
        )
        assert products_are_identifiable, "The page contains a product with an empty ID or name"


@allure.title("Product details agree with the catalog")
def test_get_existing_product(
    products_api: ProductsAPI, catalog_page: PaginatedProductResponse
) -> None:
    listed_product = catalog_page.data[0]
    with allure.step("Compare product ID, name and price between list and details"):
        response = products_api.get_product(listed_product.id)
        product = expect_json(response, HTTPStatus.OK, ProductResponse)
        id_matches = product.id == listed_product.id
        name_matches = product.name == listed_product.name
        price_matches = product.price == listed_product.price
        assert id_matches, "The detail ID differs from the list"
        assert name_matches, "The detail name differs from the list"
        assert price_matches, "The detail price differs from the list"


@allure.title("Get a nonexistent product")
def test_get_nonexistent_product(products_api: ProductsAPI) -> None:
    with allure.step("Validate the product not found response"):
        response = products_api.get_product(MISSING_PRODUCT_ID)
        error = expect_json(response, HTTPStatus.NOT_FOUND, ItemNotFoundResponse)
        has_message = bool(error.message.strip())
        assert has_message, "The not-found message is empty"


@allure.title("The first and last catalog pages have consistent metadata")
def test_catalog_page_boundaries(
    products_api: ProductsAPI, catalog_page: PaginatedProductResponse
) -> None:
    first_page = catalog_page
    assert first_page.current_page == 1
    if first_page.last_page == 1:
        assert len(first_page.data) == first_page.total
        return

    with allure.step("Read the last page reported by the catalog"):
        expected_page = first_page.last_page
        last_page = expect_json(
            products_api.list_products(page=expected_page), HTTPStatus.OK, PaginatedProductResponse
        )
        assert last_page.current_page == last_page.last_page == expected_page
        assert last_page.per_page > 0
        remaining_count = last_page.total - (expected_page - 1) * last_page.per_page
        actual_count = len(last_page.data)
        assert 0 < actual_count == remaining_count <= last_page.per_page


@allure.title("Search returns products whose names contain the query")
def test_search_products_by_name(
    products_api: ProductsAPI, catalog_page: PaginatedProductResponse
) -> None:
    query = next(
        (
            product.name.strip()
            for product in catalog_page.data
            if product.name.isascii()
            and product.name.strip()
            and not any(character in product.name for character in "%_\\")
        ),
        None,
    )
    if query is None:
        pytest.skip("The first page has no plain ASCII product name to use as a search query")

    with allure.step("Search by a product name read from the catalog"):
        page = expect_json(
            products_api.search_products(query, page=1), HTTPStatus.OK, PaginatedProductResponse
        )
        assert page.current_page == 1
        match_count = len(page.data)
        assert 0 < match_count <= min(page.per_page, page.total)
        all_names_match = all(query.casefold() in product.name.casefold() for product in page.data)
        assert all_names_match, "Search returned a name that does not contain the query"


@pytest.mark.parametrize("relation", ["brand", "category"])
@allure.title("Each filtered product has the requested relation")
def test_filter_products_by_relation(
    products_api: ProductsAPI,
    catalog_page: PaginatedProductResponse,
    relation: Literal["brand", "category"],
) -> None:
    related_id = next(
        (
            item.id
            for product in catalog_page.data
            if (item := getattr(product, relation)) is not None and item.id.strip()
        ),
        None,
    )
    if related_id is None:
        pytest.skip(f"The first page contains no product with a {relation} ID")

    with allure.step("Filter by a relation ID read from the catalog"):
        filters = {"by_brand": related_id} if relation == "brand" else {"by_category": related_id}
        page = expect_json(
            products_api.list_products(**filters), HTTPStatus.OK, PaginatedProductResponse
        )
        has_matches = bool(page.data)
        assert has_matches, "The filter excluded all products for a known relation"
        all_relations_match = all(
            (item := getattr(product, relation)) is not None and item.id == related_id
            for product in page.data
        )
        assert all_relations_match, "The result includes a product outside the requested relation"


@pytest.mark.parametrize("field", ["price", "name"])
@pytest.mark.parametrize("direction", ["asc", "desc"])
@allure.title("Products honor the requested sort order")
def test_sort_products(
    products_api: ProductsAPI, field: Literal["price", "name"], direction: Literal["asc", "desc"]
) -> None:
    with allure.step("Validate the sort order of the returned page"):
        page = expect_json(
            products_api.list_products(sort=f"{field},{direction}"),
            HTTPStatus.OK,
            PaginatedProductResponse,
        )
        if not page.data:
            pytest.fail("Sorting returned an empty page for the demo catalog", pytrace=False)
        if field == "price":
            keys = [product.price for product in page.data]
        else:
            # The contract does not define a database collation for names.
            initials = (product.name.lstrip()[:1] for product in page.data)
            keys = [
                initial.casefold()
                for initial in initials
                if initial.isascii() and initial.isalpha()
            ]
        if len(set(keys)) < 2:
            pytest.skip(f"The returned page has fewer than two comparable {field} values")
        is_ordered = keys == sorted(keys, reverse=direction == "desc")
        assert is_ordered, f"The returned page is out of order for {field},{direction}"


@allure.title("The price range returns only products inside its bounds")
def test_filter_products_by_price_range(
    products_api: ProductsAPI, catalog_page: PaginatedProductResponse
) -> None:
    price = next((product.price for product in catalog_page.data if product.price > 0), None)
    if price is None:
        pytest.skip("The first page has no positive product price to build a range around")
    minimum, maximum = price / 2, price * 1.5

    with allure.step("Filter by a price range around a known price"):
        page = expect_json(
            products_api.list_products(between=f"price,{minimum},{maximum}"),
            HTTPStatus.OK,
            PaginatedProductResponse,
        )
        has_matches = bool(page.data)
        assert has_matches, (
            "The price range excluded all products despite containing a known price"
        )
        all_prices_in_range = all(minimum <= product.price <= maximum for product in page.data)
        assert all_prices_in_range, "A product price fell outside the requested range"
