import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import earthdata

class FakeResp:
    def __init__(self, payload): self.payload = payload
    def read(self): return json.dumps(self.payload).encode()
    def __enter__(self): return self
    def __exit__(self, *a): return False

class FakeOpener:
    def __init__(self, payload): self.payload = payload; self.req = None
    def open(self, req, timeout=None):
        self.req = req; return FakeResp(self.payload)

class TestEarthdata(unittest.TestCase):
    def test_build_url(self):
        u = earthdata.build_url("collections", {"keyword": "ocean color", "page_size": 5})
        self.assertTrue(u.startswith("https://cmr.earthdata.nasa.gov/search/collections.json?"))
        self.assertIn("keyword=ocean+color", u)

    def test_parse_collections(self):
        data = {"feed": {"entry": [{"id": "C1-ORNL", "short_name": "FLUXNET", "title": "T",
                "data_center": "ORNL_DAAC", "time_start": "1993-01-01T00:00:00Z",
                "time_end": None, "doi": {"doi": "10.3334/ORNLDAAC/1335"}}]}}
        rows = earthdata.parse_collections(data)
        self.assertEqual(rows[0]["doi"], "10.3334/ORNLDAAC/1335")
        self.assertEqual(rows[0]["short_name"], "FLUXNET")

    def test_parse_granules_data_links_only(self):
        data = {"feed": {"entry": [{"id": "G1", "title": "g", "time_start": None, "time_end": None,
                "links": [{"rel": "http://esipfed.org/ns/fedsearch/1.1/data#", "href": "https://x/f.nc"},
                          {"rel": "http://esipfed.org/ns/fedsearch/1.1/metadata#", "href": "https://x/m.xml"}]}]}}
        rows = earthdata.parse_granules(data)
        self.assertEqual(rows[0]["data_links"], ["https://x/f.nc"])

    def test_token_header_not_in_url(self):
        op = FakeOpener({"feed": {"entry": []}})
        earthdata.fetch_json("https://cmr.earthdata.nasa.gov/search/collections.json", token="SECRET", opener=op)
        self.assertEqual(op.req.headers.get("Authorization"), "Bearer SECRET")
        self.assertNotIn("SECRET", op.req.full_url)

    def test_no_token_no_auth_header(self):
        op = FakeOpener({"feed": {"entry": []}})
        earthdata.fetch_json("https://cmr.earthdata.nasa.gov/search/collections.json", opener=op)
        self.assertIsNone(op.req.headers.get("Authorization"))

    def test_examples_cover_fluxnet_and_ocean(self):
        text = json.dumps(earthdata.EXAMPLES)
        self.assertIn("FLUXNET", text); self.assertIn("ocean color", text)

if __name__ == "__main__":
    unittest.main()
