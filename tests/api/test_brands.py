from http import HTTPStatus

import allure
import pytest

from tests.api.assertions import expect_json
from toolshop_qa.api.brands import BrandsAPI
from toolshop_qa.schemas.brands import BrandListResponse, BrandResponse

pytestmark = [pytest.mark.api, allure.feature("Brands")]


def _list_demo_brands(brands_api: BrandsAPI) -> list[BrandResponse]:
    brands = expect_json(brands_api.list_brands(), HTTPStatus.OK, BrandListResponse).root
    if not brands:
        pytest.fail("The demo catalog must contain at least one brand", pytrace=False)
    return brands


@allure.title("List brands in the demo catalog")
def test_list_brands(brands_api: BrandsAPI) -> None:
    with allure.step("Validate the brands array"):
        _list_demo_brands(brands_api)


@allure.title("Brand details agree with the catalog")
def test_get_existing_brand(brands_api: BrandsAPI) -> None:
    with allure.step("Select a brand from the demo catalog"):
        listed_brand = _list_demo_brands(brands_api)[0]

    with allure.step("Compare brand ID, name and slug between list and details"):
        response = brands_api.get_brand(listed_brand.id)
        brand = expect_json(response, HTTPStatus.OK, BrandResponse)
        id_matches = brand.id == listed_brand.id
        name_matches = brand.name == listed_brand.name
        slug_matches = brand.slug == listed_brand.slug
        assert id_matches, "The detail ID differs from the list"
        assert name_matches, "The detail name differs from the list"
        assert slug_matches, "The detail slug differs from the list"
