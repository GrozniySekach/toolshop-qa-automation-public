import re

from playwright.sync_api import Page, expect

from tests.ui.navigation import open_toolshop_page
from tests.ui.product_heading import read_product_heading
from toolshop_qa.settings import Settings


def test_available_product_keeps_its_catalog_name(page: Page, settings: Settings) -> None:
    open_toolshop_page(page, settings.ui_base_url)

    available_card = (
        page.locator('a[data-test^="product-"][href*="/product/"]:visible')
        .filter(has_not=page.locator('[data-test="out-of-stock"]'))
        .first
    )
    card_title = available_card.locator('[data-test="product-name"]')
    expect(card_title).to_be_visible()
    expect(card_title).to_have_text(re.compile(r"\S"))
    catalog_name = " ".join(card_title.inner_text().split())
    product_url = available_card.evaluate("link => link.href")

    card_title.click()
    expect(page).to_have_url(product_url)
    names_match = read_product_heading(page) == catalog_name
    assert names_match, "The product name differs between the catalog and the detail page"
