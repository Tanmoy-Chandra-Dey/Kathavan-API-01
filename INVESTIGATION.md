# Investigation: which 2.14.0 is in production?

**Answer: upload 2 (the CI build, 18:51 IST) is on prod-api-01.** The evidence covers prod-api-01 only; the other production servers were not checked.

The `evidence/` paths below are those of the task kit. The evidence files are not copied into this repository.

| Upload | sha256 of the archive |
| --- | --- |
| 1 (laptop, 18:44) | `a24028e9b1588e15362e6880b4878a250357be8dc64ea23181ac9b547e326735` |
| 2 (CI, 18:51) | `607c90e4d0dad15c25f5fe59b4458882531de9507f266d3e0b1896a15089848f` |

## Evidence 1: upload 2 against the server

All 31 files in upload 2 have the same hash on the server.

```
$ python tools/inspect_artifact.py evidence/upload-2/kathavan-api-2.14.0.tar.gz --against evidence/prod-api-01_release-2.14.0.sha256
server list  evidence/prod-api-01_release-2.14.0.sha256  (32 files under /opt/kathavan-api/releases/2.14.0/)
artefact     evidence/upload-2/kathavan-api-2.14.0.tar.gz  (31 files)
same hash            31
different hash       0
only in artefact     0
only on server       1
    .deployed
RESULT: NO MATCH
```

## Evidence 2: upload 1 against the server

```
$ python tools/inspect_artifact.py evidence/upload-1/kathavan-api-2.14.0.tar.gz --against evidence/prod-api-01_release-2.14.0.sha256
server list  evidence/prod-api-01_release-2.14.0.sha256  (32 files under /opt/kathavan-api/releases/2.14.0/)
artefact     evidence/upload-1/kathavan-api-2.14.0.tar.gz  (33 files)
same hash            3
different hash       28
    .gitignore
    BUILD-INFO.json
    CHANGELOG.md
    MANIFEST.json
    README.md
    VERSION
    build.py
    src/kathavan_api/__init__.py
    src/kathavan_api/__main__.py
    src/kathavan_api/__pycache__/__init__.cpython-310.pyc
    src/kathavan_api/__pycache__/__main__.cpython-310.pyc
    src/kathavan_api/__pycache__/app.cpython-310.pyc
    src/kathavan_api/__pycache__/catalogue.cpython-310.pyc
    src/kathavan_api/__pycache__/config.cpython-310.pyc
    src/kathavan_api/__pycache__/i18n.cpython-310.pyc
    src/kathavan_api/app.py
    src/kathavan_api/catalogue.py
    src/kathavan_api/config.py
    src/kathavan_api/data/catalogue-seed.json
    src/kathavan_api/i18n.py
    src/kathavan_api/locale/en.json
    src/kathavan_api/locale/hi.json
    src/kathavan_api/static/player.css
    src/kathavan_api/static/player.js
    src/kathavan_api/templates/error.html
    src/kathavan_api/templates/index.html
    src/kathavan_api/templates/series.html
    tests/test_app.py
only in artefact     2
    config/local-overrides.json
    tests/__pycache__/test_app.cpython-310.pyc
only on server       1
    .deployed
RESULT: NO MATCH
```

## Evidence 3: who built each upload

```
$ python tools/inspect_artifact.py evidence/upload-1/kathavan-api-2.14.0.tar.gz --show BUILD-INFO.json
{
  "name": "kathavan-api",
  "version": "2.14.0",
  "built_at": "2026-11-27T18:42:10+05:30",
  "build_id": "3488c0b0-5bab-4f99-8843-3f7f70b66924",
  "builder": "lipsa@LAPTOP-K7Q2M",
  "python": "3.10.11 (tags/v3.10.11:7d4cc5a, Apr  5 2023, 00:38:17) [MSC v.1929 64 bit (AMD64)]",
  "source_root": "C:\\Users\\lipsa\\work\\kathavan-api"
}
```

```
$ python tools/inspect_artifact.py evidence/upload-2/kathavan-api-2.14.0.tar.gz --show BUILD-INFO.json
{
  "name": "kathavan-api",
  "version": "2.14.0",
  "built_at": "2026-11-27T13:20:05+00:00",
  "build_id": "01cb7424-9215-4834-88ae-9722eff3096a",
  "builder": "ci@build-runner-02",
  "python": "3.10.12 (main, Nov 20 2023, 15:14:05) [GCC 11.4.0]",
  "source_root": "/home/ci/work/kathavan-api/kathavan-api"
}
```

The server's `BUILD-INFO.json` hash equals the one in upload 2 (it is not in the "different hash" list above), so the server has the file that says `ci@build-runner-02`.

## The one file "only on server"

`.deployed` is in neither upload. From its name and place, it is most likely a marker written by the deploy step after unpacking (an inference: its content is not in the evidence). It is why the tool prints `NO MATCH` although every packaged file matches.

## Why staging showed `"debug": true`

1. The old `build.py` packed every file under the repository root except `.git`, `dist` and `build` (`collect_files`). It does not read `.gitignore`.
2. Upload 1 was built on a laptop that had `config/local-overrides.json`, which contains `"debug": true`. That file went into the archive.
3. In `src/kathavan_api/config.py`, `_find_local_overrides()` (lines 19-27) looks for that file, and `load_settings()` (lines 33-35) applies it over the defaults.
4. Upload 1 was deployed to staging at 18:46, before the CI upload existed. Production got upload 2, which has no such file.

## Kinds of difference between the two uploads

- gzip header time
- files present: `config/local-overrides.json` and `tests/__pycache__/test_app.cpython-310.pyc` only in upload 1
- member order
- file mode
- uid and gid
- user and group names
- file times, including fractional seconds in PAX records
- line endings (CRLF in upload 1, LF in upload 2), and so file sizes and hashes
- `BUILD-INFO.json`: build time, build id, builder, Python version, source path
- `MANIFEST.json`: the recorded hashes
- compiled `.pyc` files

## Full comparison

```
$ python tools/inspect_artifact.py --diff evidence/upload-1/kathavan-api-2.14.0.tar.gz evidence/upload-2/kathavan-api-2.14.0.tar.gz
A  evidence/upload-1/kathavan-api-2.14.0.tar.gz
   sha256 a24028e9b1588e15362e6880b4878a250357be8dc64ea23181ac9b547e326735
B  evidence/upload-2/kathavan-api-2.14.0.tar.gz
   sha256 607c90e4d0dad15c25f5fe59b4458882531de9507f266d3e0b1896a15089848f
RESULT: DIFFERENT
  - gzip header mtime: 1795785131 (2026-11-27 13:12:11 UTC) vs 1795785605 (2026-11-27 13:20:05 UTC)
  - 2 member(s) only in A, e.g. kathavan-api-2.14.0/config/local-overrides.json, kathavan-api-2.14.0/tests/__pycache__/test_app.cpython-310.pyc
  - member order differs: position 1 is kathavan-api-2.14.0/src/kathavan_api/locale/en.json in A but kathavan-api-2.14.0/src/kathavan_api/static/icons/pause.png in B
  - mode differs in 31 of 31 common members, e.g. kathavan-api-2.14.0/src/kathavan_api/locale/en.json: '0o666' vs '0o644'
  - uid differs in 31 of 31 common members, e.g. kathavan-api-2.14.0/src/kathavan_api/locale/en.json: 0 vs 1001
  - gid differs in 31 of 31 common members, e.g. kathavan-api-2.14.0/src/kathavan_api/locale/en.json: 0 vs 1001
  - uname differs in 31 of 31 common members, e.g. kathavan-api-2.14.0/src/kathavan_api/locale/en.json: '' vs 'ci'
  - gname differs in 31 of 31 common members, e.g. kathavan-api-2.14.0/src/kathavan_api/locale/en.json: '' vs 'ci'
  - mtime differs in 31 of 31 common members, e.g. kathavan-api-2.14.0/src/kathavan_api/locale/en.json: 2026-11-27 13:11:00 UTC vs 2026-11-27 13:19:59 UTC (fractional seconds are also stored in PAX 'mtime' records)
  - size differs in 22 of 31 common members, e.g. kathavan-api-2.14.0/src/kathavan_api/locale/en.json: 226 vs 217
  - content differs in 28 of 31 common members:
    kathavan-api-2.14.0/.gitignore: only line endings differ (CRLF line breaks: 16 vs 0)
    kathavan-api-2.14.0/BUILD-INFO.json: JSON keys with different values: build_id, builder, built_at, python, source_root
    kathavan-api-2.14.0/CHANGELOG.md: only line endings differ (CRLF line breaks: 12 vs 0)
    kathavan-api-2.14.0/MANIFEST.json: JSON keys with different values: files
    kathavan-api-2.14.0/README.md: only line endings differ (CRLF line breaks: 29 vs 0)
    kathavan-api-2.14.0/VERSION: only line endings differ (CRLF line breaks: 1 vs 0)
    kathavan-api-2.14.0/build.py: only line endings differ (CRLF line breaks: 118 vs 0)
    kathavan-api-2.14.0/src/kathavan_api/__init__.py: only line endings differ (CRLF line breaks: 19 vs 0)
    kathavan-api-2.14.0/src/kathavan_api/__main__.py: only line endings differ (CRLF line breaks: 19 vs 0)
    kathavan-api-2.14.0/src/kathavan_api/app.py: only line endings differ (CRLF line breaks: 89 vs 0)
    kathavan-api-2.14.0/src/kathavan_api/catalogue.py: only line endings differ (CRLF line breaks: 47 vs 0)
    kathavan-api-2.14.0/src/kathavan_api/config.py: only line endings differ (CRLF line breaks: 42 vs 0)
    ... and 16 more
```
