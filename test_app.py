import unittest

from app import app, url_map


class ShortenerTests(unittest.TestCase):
    def setUp(self):
        url_map.clear()
        self.client = app.test_client()

    def test_short_link_redirects_to_the_target(self):
        self.client.post("/", data={"url": "https://example.com/page"})
        code = next(iter(url_map))
        response = self.client.get(f"/{code}")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "https://example.com/page")

    def test_only_http_and_https_urls_are_stored(self):
        for url in ("javascript:alert(1)", "example.com", "ftp://example.com", "https://", "http://[", ""):
            with self.subTest(url=url):
                response = self.client.post("/", data={"url": url})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(url_map, {})


if __name__ == "__main__":
    unittest.main()
