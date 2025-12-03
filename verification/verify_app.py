from playwright.sync_api import sync_playwright, expect

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        # 1. Load the page
        print("Loading page...")
        page.goto("http://localhost:5000")
        expect(page).to_have_title("Family Tree Manager")

        # 2. Add a new person
        print("Adding a person...")
        page.click("button:has-text(\"+ Add\")")
        page.wait_for_selector("#personModal", state="visible")

        page.fill("#inputName", "Playwright Test User")
        page.fill("#inputDob", "2000-01-01")
        page.fill("#inputEmail", "pt@example.com")
        page.fill("#inputAddress", "Test Address")
        page.click("button:has-text(\"Save\")")

        # Wait for modal to close and list to update
        page.wait_for_selector("#personModal", state="hidden")
        page.wait_for_selector(".list-group-item:has-text(\"Playwright Test User\")")

        # 3. Select the person to see details
        print("Selecting person...")
        page.click(".list-group-item:has-text(\"Playwright Test User\")")
        page.wait_for_selector("#detailsCard", state="visible")

        # 4. Take screenshot
        print("Taking screenshot...")
        page.screenshot(path="verification/frontend_test.png", full_page=True)
        browser.close()

if __name__ == "__main__":
    run()
