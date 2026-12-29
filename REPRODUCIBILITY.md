# Reproducibility

Lines quoted below are from `repro-before.txt`, or from the 2.14.0 comparison in [INVESTIGATION.md](INVESTIGATION.md).

| # | Source of difference | Evidence | Fix | Commit |
| --- | --- | --- | --- | --- |
| 1 | Build time in `BUILD-INFO.json` | `BUILD-INFO.json: ... built_at` | Replaced by `source_date` from `CHANGELOG.md`; time goes to `dist/build-record.json` | [86380a7](../../commit/86380a7460805494b4ea47cc71701b74e3834966) |
| 2 | Random build id | `BUILD-INFO.json: ... build_id` | Moved to the build record | [86380a7](../../commit/86380a7460805494b4ea47cc71701b74e3834966) |
| 3 | Source folder path | `BUILD-INFO.json: ... source_root` | Moved to the build record | [86380a7](../../commit/86380a7460805494b4ea47cc71701b74e3834966) |
| 4 | Builder name and Python version | 2.14.0 diff: `builder`, `python` | Moved to the build record | [86380a7](../../commit/86380a7460805494b4ea47cc71701b74e3834966) |
| 5 | Compiled `.pyc` files | `__pycache__/app.cpython-313.pyc: binary content differs` | Not packed; the syntax check no longer writes them | [9356b69](../../commit/9356b6904858dd17424ee1b85289de3df17d40cf) |
| 6 | Local and git-ignored files | `WARNING` block: `config/local-overrides.json` | Only `VERSION` and `kathavan_api/` are collected | [9356b69](../../commit/9356b6904858dd17424ee1b85289de3df17d40cf) |
| 7 | Order of archive members | `member order differs` | Members are sorted | [b4fa002](../../commit/b4fa002054de5d014d9a029dc9f631f806ea3bae) |
| 8 | Order of `MANIFEST.json` entries | `MANIFEST.json: ... files` (with the `.pyc` hashes) | `sort_keys=True` | [b4fa002](../../commit/b4fa002054de5d014d9a029dc9f631f806ea3bae) |
| 9 | File times | `mtime differs in 37 of 37` | One time for all members, from the release date | [b55fa2e](../../commit/b55fa2e4571d1c50703d1b639e038a4636d750e4) |
| 10 | File mode | `mode differs in 24 of 37` | Always `0644` | [b55fa2e](../../commit/b55fa2e4571d1c50703d1b639e038a4636d750e4) |
| 11 | Owner ids and names | 2.14.0 diff: `uid`, `gid`, `uname`, `gname` | Always `0` and empty | [b55fa2e](../../commit/b55fa2e4571d1c50703d1b639e038a4636d750e4) |
| 12 | Line endings | 2.14.0 diff: `only line endings differ` | Text is converted to LF; `.gitattributes` for checkouts | [ccd672f](../../commit/ccd672f76ee6e24080866dc6e68b3889bacc2612), [9b5ca6f](../../commit/9b5ca6ff73c7e1b75286a8b104e0f4ce4241211a) |
| 13 | gzip header time | `gzip header mtime` | Set to 0, no file name | [c8c3aa9](../../commit/c8c3aa9fdcd578da12cf14d8a2d805bc770010ce) |
| 14 | zlib version (preventive, not observed) | none | Stored (uncompressed) blocks written by the script | [c8c3aa9](../../commit/c8c3aa9fdcd578da12cf14d8a2d805bc770010ce) |

The manifest also always uses `/` in paths, so Windows builds match Linux builds ([9356b69](../../commit/9356b6904858dd17424ee1b85289de3df17d40cf)).

## Trade-off

The archive is a valid gzip file but is **not compressed**. Compressed bytes can differ between zlib libraries, which would break "same bytes on any machine". The artefact is about 51 KB.

## How to check a release

```
git clone <this repository's URL>
cd <the folder>
python build.py
python tools/hash_dist.py
```

Compare the output with `SHA256SUMS`. For 2.15.0:

```
3971a0e875875b24cbb4a278239cfa13bbc6ae70ee36d813bf3d6812e7f4892c  kathavan-api-2.15.0.tar.gz
```

Do not set `SOURCE_DATE_EPOCH` for this check: a different value gives a different hash.
