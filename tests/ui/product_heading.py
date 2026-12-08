from playwright.sync_api import Page, expect


def read_product_heading(page: Page) -> str:
    heading = page.locator('h1[data-test="product-name"]')
    expect(heading).to_be_visible()
    # Read the name from direct text nodes so the nested ECO badge is excluded.
    heading_name = heading.evaluate(
        "heading => Array.from(heading.childNodes)"
        ".filter(node => node.nodeType === Node.TEXT_NODE)"
        ".map(node => node.textContent).join('')"
    )
    return " ".join(heading_name.split())
