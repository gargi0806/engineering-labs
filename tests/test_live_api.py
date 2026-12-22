"""Optional Playwright HTTP request checks; no browser executable needed."""
import os, unittest
from playwright.sync_api import sync_playwright
@unittest.skipUnless(os.getenv("LAB_BASE_URL"), "Set LAB_BASE_URL to a running local service")
class LiveApiTests(unittest.TestCase):
    def test_health_and_auth(self):
        with sync_playwright() as p:
            client = p.request.new_context(base_url=os.environ["LAB_BASE_URL"])
            try:
                self.assertEqual(client.get("/health").json(), {"status":"ok"})
                self.assertEqual(client.get("/incidents").status, 401)
            finally: client.dispose()
