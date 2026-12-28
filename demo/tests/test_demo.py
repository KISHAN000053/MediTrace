"""Synthetic browser regression tests for the fictional Meditrace demo."""
import os
from pathlib import Path
import unittest

from playwright.sync_api import sync_playwright

PAGE = (Path(__file__).resolve().parents[1] / "index.html").as_uri()


class DemoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM_BIN"),
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.context = self.browser.new_context()
        self.page = self.context.new_page()
        self.network = []
        self.errors = []
        self.page.on("request", lambda req: self.network.append(req.url))
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.goto(PAGE)

    def tearDown(self):
        self.assertFalse(self.errors)
        self.assertFalse([url for url in self.network if url.startswith(("http:", "https:"))])
        self.context.close()

    def prescribe(self, name):
        self.page.locator("#medicine").fill(name)
        self.page.locator("#qty").fill("10")
        self.page.locator("#addPrescription").click()

    def dispense(self, quantity):
        self.page.locator("#dispensed").fill(quantity)
        self.page.locator("#dispense").click()

    def summarize(self):
        self.page.locator("#summarize").click()
        return self.page.locator("#summary").inner_text()

    def test_consecutive_dispenses_keep_selected_prescription(self):
        self.prescribe("Synthetic item A")
        self.prescribe("Synthetic item B")
        self.page.locator("#rxSelect").select_option(label="Synthetic item B — prescribed 10")
        self.dispense("2")
        self.assertEqual(self.page.locator("#rxSelect option:checked").inner_text(), "Synthetic item B — prescribed 10")
        self.dispense("3")
        summary = self.summarize()
        self.assertIn("Recorded dispensing for Synthetic item B: 5 total against 10 prescribed", summary)
        self.assertIn("No dispensing event is recorded in this demo for Synthetic item A", summary)

    def test_blank_quantity_does_not_create_dispensing_record(self):
        self.prescribe("Synthetic item A")
        dialogs = []
        self.page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
        self.dispense("")
        self.assertTrue(dialogs)
        self.assertIn("No dispensing event is recorded", self.summarize())
        self.assertNotIn("Dispensing record:", self.page.locator("#timeline").inner_text())

    def test_explicit_zero_and_reset_remain_supported(self):
        self.prescribe("Synthetic item A")
        self.dispense("0")
        self.assertIn("Recorded dispensing for Synthetic item A: 0 total", self.summarize())
        self.page.locator("#reset").click()
        self.assertEqual(self.page.locator("#rxSelect").input_value(), "")
        self.assertIn("No records available yet", self.summarize())

    def test_fictional_text_is_escaped_and_no_ingestion_claim(self):
        marker = "<img src=http://invalid.example/test onerror=alert(1)>"
        self.prescribe(marker)
        self.assertEqual(self.page.locator("#timeline img").count(), 0)
        summary = self.summarize()
        self.assertIn(marker, summary)
        self.assertIn("This does not prove the medicine was not obtained or taken.", summary)


if __name__ == "__main__":
    unittest.main()
