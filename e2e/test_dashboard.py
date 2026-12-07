"""Browser integration tests against the real local app in explicit demo mode.

Leaflet is served from its npm package and map tiles are test placeholders.
No geolocation, Webex or Cisco network request is made.
"""
import json
from pathlib import Path
import threading
import unittest
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect
from waitress import create_server
from geonet.web import create_app

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / ".local/browser-assets/node_modules/leaflet/dist"
REPORTS = ROOT / "reports/browser"


class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        REPORTS.mkdir(parents=True, exist_ok=True)
        cls.server = create_server(create_app({"GEONET_DEMO": True, "SECRET_KEY": "browser-tests"}), host="127.0.0.1", port=8090)
        cls.thread = threading.Thread(target=cls.server.run, daemon=True)
        cls.thread.start()
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.close()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width":1440, "height":1000})
        self.context.route("**/*", self.route)
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.goto("http://127.0.0.1:8090/")

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.errors, [])

    def route(self, route):
        url = urlsplit(route.request.url)
        if url.hostname == "127.0.0.1":
            return route.continue_()
        if url.hostname == "cdn.jsdelivr.net" and "/leaflet@1.9.4/dist/" in url.path:
            relative = url.path.split("/dist/", 1)[1]
            file = ASSETS / relative
            if file.is_file():
                mime = "text/css" if file.suffix == ".css" else "application/javascript" if file.suffix == ".js" else "image/png"
                return route.fulfill(path=str(file), content_type=mime, headers={"Access-Control-Allow-Origin":"*"})
        if url.hostname == "tile.openstreetmap.org":
            return route.fulfill(content_type="image/svg+xml", body='<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><rect width="256" height="256" fill="#e5ede9"/><path d="M0 0H256V256H0Z" fill="none" stroke="#cbdad2"/><text x="20" y="128" fill="#527063" font-size="12">Test map tile</text></svg>')
        return route.abort()

    def lookup(self, address):
        self.page.get_by_label("IPv4 or IPv6 address").fill(address)
        self.page.get_by_role("button", name="Look up address").click()
        expect(self.page.locator("#lookup-button")).to_be_enabled()

    def test_ipv4_map_and_interface_inventory(self):
        self.lookup("8.8.8.8")
        expect(self.page.locator("#lookup-status")).to_contain_text("Synthetic demo fixture")
        expect(self.page.locator(".leaflet-marker-icon")).to_have_count(1)
        self.page.get_by_role("button", name="Load sample interfaces").click()
        expect(self.page.locator("#device-status")).to_contain_text("No NETCONF connection")
        expect(self.page.locator("#interfaces tr")).to_have_count(2)
        self.page.screenshot(path=str(REPORTS / "desktop-demo.png"), full_page=True)

    def test_ipv6_preview_and_labeled_download(self):
        self.lookup("2606:4700:4700::1111")
        expect(self.page.locator("#ip-version")).to_have_text("IPv6")
        self.page.get_by_role("button", name="Preview Webex summary").click()
        expect(self.page.locator("#notify-preview")).to_contain_text("NO MESSAGE SENT")
        with self.page.expect_download() as download:
            self.page.get_by_role("button", name="Download lookup JSON").click()
        result = json.loads(Path(download.value.path()).read_text())
        self.assertEqual(result["mode"], "demo")
        self.assertEqual(result["lookup"]["ip"], "2606:4700:4700::1111")

    def test_invalid_input_clears_stale_results(self):
        self.lookup("8.8.8.8")
        self.lookup("192.168.1.1")
        expect(self.page.locator("#lookup-status")).to_contain_text("globally routable")
        expect(self.page.locator(".leaflet-marker-icon")).to_have_count(0)
        expect(self.page.locator("#notify-button")).to_be_disabled()
        expect(self.page.locator("#export-button")).to_be_disabled()

    def test_missing_coordinates_do_not_leave_old_marker(self):
        self.lookup("8.8.8.8")
        self.lookup("8.8.4.4")
        expect(self.page.locator("#map-status")).to_contain_text("no marker")
        expect(self.page.locator(".leaflet-marker-icon")).to_have_count(0)

    def test_unavailable_mapping_library_preserves_lookup(self):
        self.page.route("**/leaflet@1.9.4/dist/leaflet.js", lambda route: route.abort())
        self.page.reload()
        self.lookup("8.8.8.8")
        expect(self.page.locator("#result-ip")).to_have_text("8.8.8.8")
        expect(self.page.locator("#map-status")).to_contain_text("Map unavailable")

    def test_mobile_layout_has_no_document_overflow(self):
        self.page.set_viewport_size({"width":390, "height":844})
        self.lookup("2606:4700:4700::1111")
        expect(self.page.locator("#result-ip")).to_have_text("2606:4700:4700::1111")
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
        self.page.screenshot(path=str(REPORTS / "mobile-demo.png"), full_page=True)
