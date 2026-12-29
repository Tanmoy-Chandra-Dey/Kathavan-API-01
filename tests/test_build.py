import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IGNORE = shutil.ignore_patterns(".git", "dist", "build", ".repro-tmp", "__pycache__", "*.pyc")


class BuildTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name

    def copy_repo(self, name):
        path = os.path.join(self.tmp, name)
        shutil.copytree(ROOT, path, ignore=IGNORE)
        return path

    def build(self, repo):
        env = dict(os.environ)
        env.pop("SOURCE_DATE_EPOCH", None)
        subprocess.run([sys.executable, "build.py"], cwd=repo, env=env, check=True,
                       capture_output=True)
        with open(os.path.join(repo, "VERSION"), encoding="utf-8") as f:
            version = f.read().strip()
        return os.path.join(repo, "dist", f"kathavan-api-{version}.tar.gz")

    def digest(self, path):
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()

    def members(self, path):
        with tarfile.open(path, "r:gz") as tar:
            return {m.name.split("/", 1)[1]: tar.extractfile(m).read() for m in tar.getmembers()}

    def test_two_folders_give_same_hash(self):
        first = self.build(self.copy_repo("a"))
        second = self.build(self.copy_repo(os.path.join("another", "place", "b")))
        self.assertEqual(self.digest(first), self.digest(second))

    def test_only_release_files_are_packed(self):
        repo = self.copy_repo("c")
        # Plant files that must never be shipped.
        for rel in ("config/local-overrides.json", "src/kathavan_api/__pycache__/x.pyc",
                    "src/kathavan_api/.env"):
            path = os.path.join(repo, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write("{}")
        expected = {"VERSION", "BUILD-INFO.json", "MANIFEST.json"}
        source = os.path.join(ROOT, "src")
        for dirpath, dirnames, filenames in os.walk(os.path.join(source, "kathavan_api")):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for name in filenames:
                rel = os.path.relpath(os.path.join(dirpath, name), source)
                expected.add(rel.replace(os.sep, "/"))
        self.assertEqual(set(self.members(self.build(repo))), expected)

    def test_manifest_paths_and_hashes(self):
        members = self.members(self.build(self.copy_repo("d")))
        files = json.loads(members["MANIFEST.json"])["files"]
        self.assertEqual(set(files), set(members) - {"MANIFEST.json"})
        for path, digest in files.items():
            self.assertNotIn("\\", path)
            self.assertEqual(hashlib.sha256(members[path]).hexdigest(), digest, path)

    def test_crlf_source_gives_same_bytes(self):
        normal = self.build(self.copy_repo("e"))
        repo = self.copy_repo("f")
        for rel in ("VERSION", "src/kathavan_api/app.py", "src/kathavan_api/static/player.css"):
            path = os.path.join(repo, rel)
            with open(path, "rb") as f:
                data = f.read().replace(b"\r\n", b"\n")
            with open(path, "wb") as f:
                f.write(data.replace(b"\n", b"\r\n"))
        self.assertEqual(self.digest(normal), self.digest(self.build(repo)))


if __name__ == "__main__":
    unittest.main()
