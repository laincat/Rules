"""CNB Release 发布器的离线回归测试（不触网）。"""

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish_cnb_release as cnb  # noqa: E402


class StaleAssetCleanupTests(unittest.TestCase):
    """改名的旧附件必须从 CNB Release 删除，否则直链返回过期内容。"""

    def _run(self, existing):
        with tempfile.TemporaryDirectory() as tmp:
            keep = Path(tmp) / "Advertising.Drop.list"
            keep.write_text("DOMAIN-SUFFIX,x.example\n", encoding="utf-8")
            deleted: list[tuple[str, str]] = []

            def fake_delete(endpoint, slug, release_id, asset_id, name, token):
                deleted.append((name, asset_id))

            assets = [dict(asset, name=name) for name, asset in existing.items()]
            with patch.object(cnb, "get_release_by_tag",
                              return_value={"id": "77", "assets": assets}), \
                    patch.object(cnb, "upload_asset"), \
                    patch.object(cnb, "verify_published", return_value=[]), \
                    patch.object(cnb, "delete_asset", side_effect=fake_delete):
                argv = ["--files", str(keep), "--slug", "laincat/Rules",
                        "--token", "test-token"]
                with patch.object(sys, "argv", ["publish_cnb_release.py"] + argv):
                    rc = cnb.main()
            return rc, deleted

    def test_stale_asset_with_no_id_fails_closed(self):
        with self.assertRaisesRegex(RuntimeError, "对象缺少 id"):
            self._run({"Old.sgmodule": {"hash_value": "abc"}})

    def test_renamed_old_asset_is_deleted(self):
        existing = {
            "Advertising.Drop.list": {"id": "1", "hash_value": ""},
            "Advertising.Drop.rules": {"id": "2", "hash_value": "abc"},
        }
        rc, deleted = self._run(existing)
        self.assertEqual(rc, 0)
        self.assertEqual(deleted, [("Advertising.Drop.rules", "2")])

    def test_current_assets_are_never_deleted(self):
        existing = {
            "Advertising.Drop.list": {"id": "1", "hash_value": ""},
        }
        rc, deleted = self._run(existing)
        self.assertEqual(rc, 0)
        self.assertEqual(deleted, [])


class ReleaseDescriptionTests(unittest.TestCase):
    BASE = "https://cnb.cool/laincat/Rules/-/releases/download/latest"
    LEGACY = ("本 Release 的 tag 固定为 `latest`，附件在内容变化后被覆盖，"
              "所以下面的地址永远指向最新一版。\n\n固定下载地址：\n\n"
              f"- `{BASE}/Removed.sgmodule`\n")

    def test_unchanged_attachments_still_verify_the_public_bytes(self):
        import hashlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'AI.list'
            path.write_bytes(b'expected')
            asset = {'name': path.name, 'hash_value': hashlib.sha256(b'expected').hexdigest()}
            release = {'id': '77', 'assets': [asset], 'body': 'human note'}
            with patch.object(cnb, 'get_release_by_tag', return_value=release) as lookup, \
                    patch.object(cnb, 'upload_asset') as upload, \
                    patch.object(cnb.urllib.request, 'urlopen', return_value=io.BytesIO(b'stale')), \
                    patch.object(sys, 'argv', ['publish', '--files', str(path), '--slug',
                                               'laincat/Rules', '--token', 'test-token']):
                self.assertEqual(cnb.main(), 1)
            upload.assert_not_called()
            lookup.assert_called_once()

    def test_legacy_description_only(self):
        self.assertTrue(cnb.is_legacy_generated_body(self.LEGACY, "latest", self.BASE))
        self.assertFalse(cnb.is_legacy_generated_body(self.LEGACY + "\nMaintainer note.",
                                                      "latest", self.BASE))
        self.assertFalse(cnb.is_legacy_generated_body("Handwritten.", "latest", self.BASE))
        self.assertFalse(cnb.is_legacy_generated_body(None, "latest", self.BASE))

    def test_body_patch_uses_official_partial_update_contract(self):
        with patch.object(cnb, "_api", return_value=(200, {})) as api:
            cnb.update_release_body(cnb.DEFAULT_ENDPOINT, "laincat/Rules", "77", "note", "token")
        api.assert_called_once_with("PATCH", "https://api.cnb.cool/laincat/Rules/-/releases/77",
                                    "token", {"body": "note"})

    def test_migrates_only_after_assets_and_manifest_are_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            for name in ("source-status.json", cnb.MANIFEST):
                (stage / name).write_text(name, encoding="utf-8")
            wanted = {"source-status.json", cnb.MANIFEST}
            current = {"id": "77", "body": self.LEGACY,
                       "assets": [{"name": "Removed.sgmodule", "id": "2"}]}
            after = {"id": "77", "body": cnb.default_release_body("latest", self.BASE, wanted)}
            actions = []
            with patch.object(cnb, "get_release_by_tag", side_effect=[current, current, after]), \
                    patch.object(cnb, "upload_asset", side_effect=lambda *a: actions.append(a[3])), \
                    patch.object(cnb, "delete_asset", side_effect=lambda *a: actions.append("delete")), \
                    patch.object(cnb, "verify_published", side_effect=lambda *a: actions.append("verify") or []), \
                    patch.object(cnb, "update_release_body", side_effect=lambda *a: actions.append("patch")), \
                    patch.object(sys, "argv", ["publish", "--files-dir", tmp, "--slug",
                                              "laincat/Rules", "--token", "test-token"]):
                self.assertEqual(cnb.main(), 0)
            self.assertEqual(actions, ["source-status.json", "delete", cnb.MANIFEST, "verify", "patch"])
            self.assertIn(cnb.MANIFEST, after["body"])
            self.assertNotIn("Removed.sgmodule", after["body"])


if __name__ == "__main__":
    unittest.main()
