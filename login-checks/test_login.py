"""Three sign-in checks for the public SauceDemo practice shop."""
import re
import unittest

from playwright.sync_api import expect, sync_playwright


class LoginChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        runtime = sync_playwright().start()
        cls.addClassCleanup(runtime.stop)
        cls.browser = runtime.chromium.launch(headless=True)
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        context = self.browser.new_context()
        self.addCleanup(context.close)
        self.page = context.new_page()
        self.page.goto("https://www.saucedemo.com/", wait_until="domcontentloaded",
                       timeout=60000)
        self.password = self.page.locator(".login_password").inner_text().splitlines()[-1].strip()

    def login(self, username, password):
        self.page.locator("#user-name").fill(username)
        self.page.locator("#password").fill(password)
        self.page.locator("#login-button").click()

    def assert_refused(self, message):
        expect(self.page.locator('[data-test="error"]')).to_have_text(message)
        expect(self.page.locator("#login-button")).to_be_visible()
        expect(self.page.locator(".inventory_list")).to_have_count(0)

    def test_01_standard_user(self):
        self.login("standard_user", self.password)
        expect(self.page).to_have_url(re.compile(r"/inventory\.html$"))
        expect(self.page.locator(".title")).to_have_text("Products")
        expect(self.page.locator(".inventory_item").first).to_be_visible()

    def test_02_locked_user(self):
        self.login("locked_out_user", self.password)
        self.assert_refused("Epic sadface: Sorry, this user has been locked out.")

    def test_03_incorrect_password(self):
        self.login("standard_user", "intentionally-incorrect")
        self.assert_refused("Epic sadface: Username and password do not match any user in this service")


if __name__ == "__main__":
    unittest.main(verbosity=2)
