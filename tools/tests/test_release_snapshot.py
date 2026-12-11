"""Regression coverage for exact-set verification of a rolling release."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import release_snapshot as snapshot  # noqa: E402


class ReleaseSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.dumps({
            "schema": 1,
            "source_sha": "a" * 40,
            "files": {"keep.sgmodule": "b" * 64},
        }).encode()
        self.assets = {
            snapshot.MANIFEST: {"digest": "sha256:" + snapshot.sha(self.raw)},
            "keep.sgmodule": {"digest": "sha256:" + "b" * 64},
        }

    def test_matching_snapshot(self):
        self.assertEqual(snapshot.validate_metadata(self.raw, self.assets)["source_sha"], "a" * 40)

    def test_rejects_retired_asset_not_in_manifest(self):
        self.assets["old.sgmodule"] = {"digest": "sha256:" + "c" * 64}
        with self.assertRaisesRegex(ValueError, "unexpected release assets: old.sgmodule"):
            snapshot.validate_metadata(self.raw, self.assets)

    def test_rejects_missing_file(self):
        del self.assets["keep.sgmodule"]
        with self.assertRaisesRegex(ValueError, "missing release assets: keep.sgmodule"):
            snapshot.validate_metadata(self.raw, self.assets)

    def test_rejects_duplicate_asset_name(self):
        with self.assertRaisesRegex(ValueError, "duplicate release asset name"):
            snapshot.assets_by_name({"assets": [{"name": "x"}, {"name": "x"}]})

    def test_rejects_changed_marker_digest(self):
        self.assets[snapshot.MANIFEST]["digest"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(ValueError, "manifest digest mismatch"):
            snapshot.validate_metadata(self.raw, self.assets)
