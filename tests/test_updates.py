import io
import json
import unittest

from osleepy import __version__, updates

PAGE = "https://github.com/PepewowPython/OSleepy/releases"


def release(tag, draft=False, url=None):
    return {"tag_name": tag, "draft": draft, "html_url": url or f"{PAGE}/tag/{tag}"}


class VersionTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(updates.parse_version("0.1.0b4"), (0, 1, 0, 1, 4))
        self.assertEqual(updates.parse_version("v1.2"), (1, 2, 0, 3, 0))
        self.assertEqual(updates.parse_version("1.0.0rc1"), (1, 0, 0, 2, 1))
        for bad in ["", "latest", "1", "1.x", "v1.0.0-beta", None]:
            self.assertIsNone(updates.parse_version(bad))

    def test_order(self):
        order = ["0.1.0a1", "0.1.0b1", "0.1.0b2", "0.1.0b10", "0.1.0rc1", "0.1.0", "0.1.1", "0.2.0b1", "1.0.0"]
        keys = [updates.parse_version(v) for v in order]
        self.assertEqual(keys, sorted(keys))

    def test_current_version_is_valid(self):
        self.assertIsNotNone(updates.parse_version(__version__))


class SelectUpdateTests(unittest.TestCase):
    def test_newer_release(self):
        found = updates.select_update([release("v0.1.0b3"), release("v0.1.0b5"), release("v0.1.0b4")], "0.1.0b4")
        self.assertEqual(found, updates.Update("0.1.0b5", f"{PAGE}/tag/v0.1.0b5"))

    def test_up_to_date_or_older(self):
        self.assertIsNone(updates.select_update([release("v0.1.0b4")], "0.1.0b4"))
        self.assertIsNone(updates.select_update([release("v0.1.0b1")], "0.1.0b4"))
        self.assertIsNone(updates.select_update([], "0.1.0b4"))

    def test_drafts_and_bad_tags_ignored(self):
        data = [release("v9.0.0", draft=True), release("nightly"), {"tag_name": 5}, "x", release("v0.1.0b5")]
        self.assertEqual(updates.select_update(data, "0.1.0b4").version, "0.1.0b5")

    def test_foreign_urls_replaced_by_releases_page(self):
        for url in ["https://evil.example/OSleepy.apk", "https://github.com/otro/OSleepy/releases/x",
                    "javascript:alert(1)", None, 42, f"{PAGE}/tag/v1 x"]:
            with self.subTest(url=url):
                data = [{"tag_name": "v9.0.0", "draft": False, "html_url": url}]
                found = updates.select_update(data, "0.1.0b4")
                self.assertEqual(found.url, PAGE)

    def test_bad_payloads(self):
        for data in [None, {}, "x", 3]:
            self.assertIsNone(updates.select_update(data, "0.1.0b4"))


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FetchTests(unittest.TestCase):
    def test_request_is_fixed_and_read_only(self):
        seen = []

        def opener(request, timeout):
            seen.append((request.full_url, request.get_method(), timeout, request.data))
            return FakeResponse(json.dumps([release("v0.1.0b9")]).encode())

        data = updates.fetch_releases(opener)
        self.assertEqual(data[0]["tag_name"], "v0.1.0b9")
        self.assertEqual(seen, [(updates.API_URL, "GET", updates.TIMEOUT_S, None)])

    def test_network_error(self):
        def opener(request, timeout):
            raise OSError("sin red")

        with self.assertRaises(updates.UpdateError):
            updates.fetch_releases(opener)

    def test_invalid_or_huge_response(self):
        for body in [b"no json", b'{"message": "rate limited"}', b"[" + b" " * updates.MAX_BYTES + b"]"]:
            with self.subTest(size=len(body)):
                with self.assertRaises(updates.UpdateError):
                    updates.fetch_releases(lambda r, timeout, b=body: FakeResponse(b))

    def test_open_release_page_validates(self):
        opened = []
        updates.open_release_page("https://evil.example/", opener=opened.append)
        updates.open_release_page(f"{PAGE}/tag/v1.0.0", opener=opened.append)
        self.assertEqual(opened, [PAGE, f"{PAGE}/tag/v1.0.0"])


if __name__ == "__main__":
    unittest.main()
