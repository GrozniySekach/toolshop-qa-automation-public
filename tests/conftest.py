from collections.abc import Iterator

import pytest
from requests import Session

from toolshop_qa.api.products import ProductsAPI
from toolshop_qa.api.transport import HttpTransport
from toolshop_qa.settings import Settings


@pytest.fixture(scope="session")
def settings(pytestconfig: pytest.Config) -> Settings:
    return Settings.from_env(pytestconfig.rootpath / ".env")


@pytest.fixture
def api_transport(settings: Settings) -> Iterator[HttpTransport]:
    with Session() as session:
        yield HttpTransport(session, settings)


@pytest.fixture
def products_api(api_transport: HttpTransport) -> ProductsAPI:
    return ProductsAPI(api_transport)
