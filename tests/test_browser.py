"""Playwright smoke test against a locally running API."""
import os, unittest
from playwright.sync_api import sync_playwright
@unittest.skipUnless(os.getenv("LAB_BASE_URL"), "Set LAB_BASE_URL to a running local service")
class BrowserTests(unittest.TestCase):
    def test_openapi_and_unauthorized(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, executable_path=os.getenv("CHROMIUM_PATH") or None)
            try:
                page = browser.new_page()
                response = page.goto(os.environ["LAB_BASE_URL"] + "/openapi.json")
                self.assertEqual(response.status, 200)
                self.assertEqual(response.json()["info"]["title"], "Ops incident lab")
                response = page.goto(os.environ["LAB_BASE_URL"] + "/incidents")
                self.assertEqual(response.status, 401)
            finally: browser.close()
