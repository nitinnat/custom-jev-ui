from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def submit(page, prompt: str) -> None:
    page.get_by_role("textbox", name="Ask Custom Jev UI").fill(prompt)
    page.get_by_role("button", name="Send request").click()


def main() -> None:
    output = Path("/tests/screenshots")
    output.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto("http://frontend:5173")
        expect(page.locator("h1")).to_contain_text("What would you like to explore?")

        submit(page, "Build an elegant executive finance dashboard with spending KPIs, trends, categories, and recent activity. Make it calm, premium, and highly scannable.")
        expect(page.locator(".canvas-grid .block").first).to_be_visible(timeout=30000)
        assert page.locator(".presentation-section").count() == 0
        page.screenshot(path=output / "dashboard-desktop.png", full_page=True)

        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path=output / "dashboard-mobile.png", full_page=True)

        page.set_viewport_size({"width": 1440, "height": 900})
        page.get_by_role("button", name="New view").click()
        submit(page, "Create a refined product landing page for this finance service with a minimal navigation, editorial hero, capability grid, trustworthy service facts, product preview, testimonial, FAQ, CTA, and footer. Make it sophisticated and restrained.")
        expect(page.locator(".presentation-section").first).to_be_visible(timeout=30000)
        assert page.locator(".presentation-section .block-header").count() == 0
        page.screenshot(path=output / "landing-desktop.png", full_page=True)

        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path=output / "landing-mobile.png", full_page=True)
        print("landing sections", page.locator(".presentation-section").count())

        page.set_viewport_size({"width": 1440, "height": 900})
        page.get_by_role("button", name="New canvas").first.click()
        submit(page, "Show recent transactions in a dense operational workspace with a dark theme and sidebar navigation. Put search and record inspection first.")
        expect(page.locator(".data-explorer").first).to_be_visible(timeout=30000)
        page.screenshot(path=output / "operations-desktop.png", full_page=True)
        page.locator(".explorer-list button, .explorer-cards button, tbody tr").first.click()
        expect(page.get_by_text("Record details")).to_be_visible()
        page.screenshot(path=output / "operations-inspection.png", full_page=True)
        page.get_by_role("button", name="Close").click()

        submit(page, "Add the 90 day spending trend alongside this and keep the layout compact and analytical.")
        expect(page.get_by_text("Daily spending")).to_be_visible(timeout=30000)
        page.screenshot(path=output / "operations-refined.png", full_page=True)
        browser.close()


if __name__ == "__main__":
    main()
