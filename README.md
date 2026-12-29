# Task 2: Reproducible Release Build

# kathavan-api

Catalogue API and web player shell for the Kathavan audio app.
Kathavan Audio Pvt Ltd is a fictional company created for a Torodo internship task.

Standard library only. Python 3.9 or newer.

## Run locally

```
cd src
python -m kathavan_api
```

Then open http://127.0.0.1:8000/ and http://127.0.0.1:8000/healthz

## Run the tests

```
python -m unittest discover -s tests -v
```

## Build the release artefact

```
python build.py
```

The artefact is written to `dist/kathavan-api-<version>.tar.gz`.

## Tools

- `tools/inspect_artifact.py` lists what is inside an artefact, compares two artefacts,
  or compares an artefact with a list of file hashes from a server.
- `tools/verify_repro.py` builds the artefact twice in two different folders and
  reports every difference between the two results.
- `tools/hash_dist.py` prints the SHA-256 of the artefact in `dist/` (used by CI).

## Reproducible build

SHA-256 of 2.15.0:

```
3971a0e875875b24cbb4a278239cfa13bbc6ae70ee36d813bf3d6812e7f4892c
```

- Green workflow run: ADD LINK
- Failed "before" run: ADD LINK
- Details: [INVESTIGATION.md](INVESTIGATION.md), [REPRODUCIBILITY.md](REPRODUCIBILITY.md)

```
$ python tools/inspect_artifact.py dist/kathavan-api-2.15.0.tar.gz
file        dist/kathavan-api-2.15.0.tar.gz
size        51223 bytes
sha256      3971a0e875875b24cbb4a278239cfa13bbc6ae70ee36d813bf3d6812e7f4892c
tar sha256  fbab725e29c8958886057e89d19068cb35d430b2da65176fd25dcf2c306a25b2   (uncompressed tar stream)
gzip header mtime=0 (1970-01-01 00:00:00 UTC) filename=None os=255
members     20

mode      uid/gid   uname/gname      mtime (UTC)                size  sha256        name
0o644     0/0       -/-              2026-12-10 00:00:00 UTC      82  ee9ba8a2ad5d  kathavan-api-2.15.0/BUILD-INFO.json
0o644     0/0       -/-              2026-12-10 00:00:00 UTC    1972  4c1e67fb71d4  kathavan-api-2.15.0/MANIFEST.json
0o644     0/0       -/-              2026-12-10 00:00:00 UTC       7  c90c30582907  kathavan-api-2.15.0/VERSION
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     674  1e4ff872edfe  kathavan-api-2.15.0/kathavan_api/__init__.py
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     523  2c5bd09b73a6  kathavan-api-2.15.0/kathavan_api/__main__.py
0o644     0/0       -/-              2026-12-10 00:00:00 UTC    3859  88023cbf5cfe  kathavan-api-2.15.0/kathavan_api/app.py
0o644     0/0       -/-              2026-12-10 00:00:00 UTC    1468  881b34fdb04d  kathavan-api-2.15.0/kathavan_api/catalogue.py
0o644     0/0       -/-              2026-12-10 00:00:00 UTC    1353  e25b5e3202d2  kathavan-api-2.15.0/kathavan_api/config.py
0o644     0/0       -/-              2026-12-10 00:00:00 UTC   14031  a2d5951bcd25  kathavan-api-2.15.0/kathavan_api/data/catalogue-seed.json
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     551  dc85e71096b3  kathavan-api-2.15.0/kathavan_api/i18n.py
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     217  98c20572081b  kathavan-api-2.15.0/kathavan_api/locale/en.json
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     336  1d164a2173c8  kathavan-api-2.15.0/kathavan_api/locale/hi.json
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     320  095dc364ffa6  kathavan-api-2.15.0/kathavan_api/static/icons/logo.png
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     109  311a9249f82f  kathavan-api-2.15.0/kathavan_api/static/icons/pause.png
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     165  43908426e707  kathavan-api-2.15.0/kathavan_api/static/icons/play.png
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     694  2288453faee8  kathavan-api-2.15.0/kathavan_api/static/player.css
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     347  552276e27f64  kathavan-api-2.15.0/kathavan_api/static/player.js
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     285  569a86c3669b  kathavan-api-2.15.0/kathavan_api/templates/error.html
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     840  a5d7feb376d3  kathavan-api-2.15.0/kathavan_api/templates/index.html
0o644     0/0       -/-              2026-12-10 00:00:00 UTC     277  5ffae9d9a0e1  kathavan-api-2.15.0/kathavan_api/templates/series.html
```
