from http import HTTPStatus

import allure
import pytest

from tests.api.assertions import expect_json
from toolshop_qa.api.categories import CategoriesAPI
from toolshop_qa.schemas.categories import CategoryListResponse, CategoryResponse

pytestmark = [pytest.mark.api, allure.feature("Categories")]


def _list_demo_categories(categories_api: CategoriesAPI) -> list[CategoryResponse]:
    response = categories_api.list_categories()
    categories = expect_json(response, HTTPStatus.OK, CategoryListResponse).root
    if not categories:
        pytest.fail("The demo catalog must contain at least one category", pytrace=False)
    return categories


@allure.title("List categories in the demo catalog")
def test_list_categories(categories_api: CategoriesAPI) -> None:
    with allure.step("Validate the categories array"):
        _list_demo_categories(categories_api)


@allure.title("Category tree details agree with the catalog")
def test_get_existing_category(categories_api: CategoriesAPI) -> None:
    with allure.step("Select a category from the demo catalog"):
        categories = _list_demo_categories(categories_api)
        listed_category = next(
            (category for category in categories if category.parent_id is None), categories[0]
        )

    with allure.step("Compare category ID, name and slug and validate subcategories"):
        response = categories_api.get_category(listed_category.id)
        category = expect_json(response, HTTPStatus.OK, CategoryResponse)
        id_matches = category.id == listed_category.id
        name_matches = category.name == listed_category.name
        slug_matches = category.slug == listed_category.slug
        assert id_matches, "The detail ID differs from the list"
        assert name_matches, "The detail name differs from the list"
        assert slug_matches, "The detail slug differs from the list"
