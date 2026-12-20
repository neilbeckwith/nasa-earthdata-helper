#!/usr/bin/env python3
"""NASA Earthdata CMR search helper (read only, standard library Python).

Search collections and granules in NASA's Common Metadata Repository.
CMR search is public, and anybody can search freely. Anybody can get a
free Earthdata token for downloading data files. Earthdata Helper searches
and lists metadata and data links. Set EARTHDATA_TOKEN in the shell environment. Earthdata Helper
sends the token as a bearer header. The token stays in the shell
environment.

Examples:
  python3 earthdata.py collections --keyword FLUXNET
  python3 earthdata.py collections --keyword "ocean color chlorophyll"
  python3 earthdata.py granules --short-name MODISA_L3m_CHL --page-size 5
  python3 earthdata.py examples
"""
import argparse, json, os, sys, urllib.parse, urllib.request

HOST = "cmr.earthdata.nasa.gov"
BASE = f"https://{HOST}/search"

EXAMPLES = [
    {"topic": "terrestrial carbon flux towers", "command": "python3 earthdata.py collections --keyword FLUXNET"},
    {"topic": "ocean colour chlorophyll", "command": 'python3 earthdata.py collections --keyword "ocean color chlorophyll"'},
    {"topic": "sea surface temperature", "command": 'python3 earthdata.py collections --keyword "sea surface temperature"'},
    {"topic": "sea surface height altimetry", "command": 'python3 earthdata.py collections --keyword "sea surface height"'},
    {"topic": "soil moisture", "command": 'python3 earthdata.py collections --keyword "soil moisture"'},
    {"topic": "granules in a collection", "command": "python3 earthdata.py granules --short-name MODISA_L3m_CHL --page-size 5"},
]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("verify the endpoint URL")

def build_url(kind, params):
    return f"{BASE}/{kind}.json?" + urllib.parse.urlencode(params)

def fetch_json(url, token=None, opener=None):
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    open_fn = opener.open if opener else urllib.request.build_opener(NoRedirect()).open
    with open_fn(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def parse_collections(data):
    out = []
    for e in data.get("feed", {}).get("entry", []):
        doi = e.get("doi")
        out.append({
            "id": e.get("id"), "short_name": e.get("short_name"),
            "title": e.get("title"), "data_center": e.get("data_center"),
            "time_start": e.get("time_start"), "time_end": e.get("time_end"),
            "doi": doi.get("doi") if isinstance(doi, dict) else doi,
        })
    return out

def parse_granules(data):
    out = []
    for e in data.get("feed", {}).get("entry", []):
        links = [l.get("href") for l in e.get("links", []) if l.get("rel", "").endswith("/data#")]
        out.append({
            "id": e.get("id"), "title": e.get("title"),
            "time_start": e.get("time_start"), "time_end": e.get("time_end"),
            "data_links": links,
        })
    return out

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collections", help="search collections by keyword")
    c.add_argument("--keyword", required=True)
    c.add_argument("--page-size", type=int, default=20)
    g = sub.add_parser("granules", help="search granules in a collection")
    g.add_argument("--short-name", required=True)
    g.add_argument("--page-size", type=int, default=20)
    g.add_argument("--temporal", help="ISO range, e.g. 2024-01-01T00:00:00Z,2024-01-31T23:59:59Z")
    sub.add_parser("examples", help="print example searches")
    a = p.parse_args(argv)
    token = os.environ.get("EARTHDATA_TOKEN")
    if a.cmd == "examples":
        print(json.dumps({"examples": EXAMPLES}, indent=2)); return 0
    if a.cmd == "collections":
        url = build_url("collections", {"keyword": a.keyword, "page_size": a.page_size})
        rows = parse_collections(fetch_json(url, token))
        print(json.dumps({"keyword": a.keyword, "count_returned": len(rows), "collections": rows}, indent=2))
    else:
        params = {"short_name": a.short_name, "page_size": a.page_size}
        if a.temporal: params["temporal"] = a.temporal
        rows = parse_granules(fetch_json(build_url("granules", params), token))
        print(json.dumps({"short_name": a.short_name, "count_returned": len(rows), "granules": rows}, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
