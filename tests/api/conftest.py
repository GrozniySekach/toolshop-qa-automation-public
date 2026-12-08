import pytest

from toolshop_qa.api.brands import BrandsAPI
from toolshop_qa.api.categories import CategoriesAPI
from toolshop_qa.api.transport import HttpTransport


@pytest.fixture
def brands_api(api_transport: HttpTransport) -> BrandsAPI:
    return BrandsAPI(api_transport)


@pytest.fixture
def categories_api(api_transport: HttpTransport) -> CategoriesAPI:
    return CategoriesAPI(api_transport)
