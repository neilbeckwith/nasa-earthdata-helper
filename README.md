# NASA Earthdata Helper

**Live site:** [neilbeckwith.github.io/nasa-earthdata-helper](https://neilbeckwith.github.io/nasa-earthdata-helper/)

A small read-only command line helper for searching NASA Earthdata through the Common Metadata Repository (CMR) API. Built with standard library Python.

CMR search is public, and anybody can search freely. Anybody can get a free Earthdata token for downloading data files. Earthdata Helper searches and lists metadata and data links. Set `EARTHDATA_TOKEN` in the shell environment. Earthdata Helper sends the token as a bearer header. The token stays in the shell environment.

Interactive field: [orbital swath field](https://neilbeckwith.github.io/nasa-earthdata-helper/field.html) — swaths, revisit, cloud masking, and granule flow over a study tile, with live illustrative readouts for choosing collections.

## Use

```bash
python3 earthdata.py collections --keyword FLUXNET
python3 earthdata.py collections --keyword "ocean color chlorophyll"
python3 earthdata.py collections --keyword "sea surface temperature"
python3 earthdata.py granules --short-name MODISA_L3m_CHL --page-size 5
python3 earthdata.py examples
```

Output is JSON: collection id, short name, title, data centre, time range and DOI, or granule id, time range and data links.

## What is in Earthdata

Terrestrial: FLUXNET tower collections at ORNL DAAC, land surface temperature, soil moisture, vegetation indices. Ocean: ocean colour chlorophyll, sea surface temperature, sea surface height, salinity and winds through OB.DAAC and PO.DAAC.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Sources

- NASA Earthdata, Common Metadata Repository search API. https://cmr.earthdata.nasa.gov/search/
- NASA Earthdata login and token generation. https://urs.earthdata.nasa.gov/
