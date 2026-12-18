import pytest
from playwright.sync_api import Page


def open_toolshop_page(page: Page, url: str) -> None:
    response = page.goto(url, wait_until="domcontentloaded")
    if response is None:
        pytest.fail("Toolshop UI navigation returned no HTTP response", pytrace=False)
    if response.header_value("cf-mitigated") == "challenge":
        pytest.fail(
            f"Cloudflare challenged Toolshop UI navigation (HTTP {response.status})",
            pytrace=False,
        )
    if not response.ok:
        pytest.fail(f"Toolshop UI navigation returned HTTP {response.status}", pytrace=False)
