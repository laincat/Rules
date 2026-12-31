"""Offline command-level tests for resumable publication. No credentials or network."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish_release as pub
import release_snapshot as snapshot

SOURCE = 'b' * 40
OLD = 'a' * 40
REPORT = 'source-status.md'
SEAL = snapshot.MANIFEST


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name in ('keep.list', REPORT):
            (self.root / name).write_bytes(b'current')
        snapshot.build(self.root, SOURCE)
        self.raw = (self.root / SEAL).read_bytes()
        self.main = self.tag = SOURCE
        self.release_id = 37
        self.serial = 100
        self.assets = {}
        self.put('keep.list', b'current')
        self.put(SEAL, b'old')
        self.writes = []
        self.failures = []
        self.read_errors = 0
        self.enterContext(patch.object(pub, 'command', self.command))
        self.sleep = self.enterContext(patch.object(pub.time, 'sleep'))

    def put(self, name, data):
        self.serial += 1
        self.assets[name] = dict(id=self.serial, name=name, state='uploaded',
                                 size=len(data), digest='sha256:' + snapshot.sha(data))

    def command(self, *args):
        if args[:2] == ('git', 'ls-remote'):
            tag = f'{self.tag}\t{pub.TAG}\n' if self.tag else ''
            return f'{self.main}\trefs/heads/main\n{tag}'.encode()
        if args[:2] == ('git', 'merge-base'):
            self.assertEqual(args[2:], ('--is-ancestor', OLD, SOURCE))
        elif args[:2] == ('git', 'ls-tree'):
            return b'Surge/Ruleset/old.list\0'
        elif args[:2] == ('git', 'show'):
            self.assertEqual(args[2], OLD + ':Surge/Ruleset/old.list')
            return b'retired'
        elif args[:2] == ('git', 'push'):
            self.assertIn('--force-with-lease=' + pub.TAG + ':' + (self.tag or ''), args)
            self.assertEqual(args[-1], SOURCE + ':' + pub.TAG)
            self.writes.append('tag')
            self.tag = SOURCE
        elif args[:3] == ('gh', 'release', 'create'):
            self.assertIn('--verify-tag', args)
            self.writes.append('create')
            self.release_id = 38
        elif args[:4] == ('gh', 'api', '-X', 'DELETE'):
            asset_id = int(args[-1].split('/')[-1])
            name, = [n for n, a in self.assets.items() if a['id'] == asset_id]
            self.writes.append('delete ' + name)
            del self.assets[name]
        elif args[:2] == ('gh', 'api'):
            self.assertEqual(args[2], 'repos/example/project/releases?per_page=2')
            if self.read_errors:
                self.read_errors -= 1
                raise subprocess.CalledProcessError(1, args)
            if not self.release_id:
                return b'[]'
            return json.dumps([dict(id=self.release_id, tag_name='latest', draft=False,
                                    prerelease=False, assets=list(self.assets.values()))]).encode()
        elif args[:4] == ('gh', 'release', 'upload', 'latest'):
            self.assertNotIn('--clobber', args)
            path = Path(args[4])
            self.assertNotIn(path.name, self.assets)
            self.writes.append(path.name)
            outcome = self.failures.pop(0) if self.failures else 'ok'
            if outcome == 'missing':
                raise subprocess.CalledProcessError(1, args)
            if outcome == 'silent':
                return b''
            if outcome == 'starter':
                self.put(path.name, b'')
                self.assets[path.name].update(state='starter', digest=None)
                raise subprocess.CalledProcessError(1, args)
            if outcome in ('main', 'tag', 'release_id'):
                setattr(self, outcome, 'c' * 40)
                raise subprocess.CalledProcessError(1, args)
            if outcome == 'foreign':
                self.put('keep.list', b'concurrent')
            self.put(path.name, b'conflict' if outcome == 'conflict' else path.read_bytes())
            if outcome == 'lost':
                raise subprocess.TimeoutExpired(args, 90)
            if outcome == 'read':
                self.read_errors = 1
        else:
            self.fail(args)
        return b''

    def publish(self):
        pub.Publisher('example/project', SOURCE, self.root).publish(self.raw)
        snapshot.validate_metadata(self.raw, self.assets)

    def test_missing_status_then_seal_and_noop_reentry(self):
        self.failures = ['missing', 'silent']
        self.publish()
        self.assertEqual(self.writes, [REPORT] * 3 + ['delete ' + SEAL, SEAL])
        self.assertEqual([c.args[0] for c in self.sleep.call_args_list], [2, 4])
        self.writes.clear()
        self.publish()
        self.assertEqual(self.writes, [])

    def test_response_lost_after_write_and_transient_metadata_error(self):
        self.put(REPORT, b'old')
        self.failures = ['lost', 'read']
        self.publish()
        self.assertEqual(self.writes, ['delete ' + REPORT, REPORT, 'delete ' + SEAL, SEAL])

    def test_failed_starter_is_removed_by_id_only(self):
        self.failures = ['starter']
        self.publish()
        self.assertEqual(self.writes[:3], [REPORT, 'delete ' + REPORT, REPORT])

    def test_bounded_failure_preserves_old_marker(self):
        old = self.assets[SEAL].copy()
        self.failures = ['missing'] * 3
        with self.assertRaises(RuntimeError):
            self.publish()
        self.assertEqual(self.assets[SEAL], old)
        self.assertEqual(self.writes, [REPORT] * 3)

    def test_interrupted_seal_resumes_only_marker(self):
        self.failures = ['ok'] + ['missing'] * 3
        with self.assertRaises(RuntimeError):
            self.publish()
        self.assertNotIn(SEAL, self.assets)
        self.writes.clear()
        self.publish()
        self.assertEqual(self.writes, [SEAL])

    def test_main_tag_release_and_asset_drift_stop_without_clobber(self):
        for fault in ('main', 'tag', 'release_id', 'foreign', 'conflict'):
            with self.subTest(fault=fault):
                self.main = self.tag = SOURCE
                self.release_id = 37
                self.assets.pop(REPORT, None)
                self.put('keep.list', b'current')
                self.writes.clear()
                self.failures = [fault]
                with self.assertRaises(ValueError):
                    self.publish()
                self.assertEqual(self.writes, [REPORT])
                if fault == 'foreign':
                    self.assertTrue(pub.matches(self.assets['keep.list'], snapshot.sha(b'concurrent')))
                if fault == 'conflict':
                    self.assertTrue(pub.matches(self.assets[REPORT], snapshot.sha(b'conflict')))

    def test_unknown_or_modified_retired_file_aborts_before_writes(self):
        self.tag = OLD
        self.put('old.list', b'modified by someone else')
        with self.assertRaisesRegex(ValueError, 'unrecognized'):
            self.publish()
        self.put('old.list', b'retired')
        self.put('private.txt', b'unrelated')
        with self.assertRaisesRegex(ValueError, 'unrecognized'):
            self.publish()
        self.assertEqual(self.writes, [])
        self.assertEqual(len(self.assets), 4)

    def test_remove_only_proven_retirement_before_advancing_with_lease(self):
        self.tag = OLD
        self.put('old.list', b'retired')
        self.publish()
        self.assertEqual(self.writes, ['delete old.list', 'tag', REPORT, 'delete ' + SEAL, SEAL])

    def test_unavailable_metadata_does_not_create_release(self):
        self.read_errors = 3
        with self.assertRaises(subprocess.CalledProcessError):
            self.publish()
        self.assertEqual(self.writes, [])

    def test_initial_release_also_seals_last(self):
        self.release_id = self.tag = None
        self.assets.clear()
        self.publish()
        self.assertEqual(self.writes, ['tag', 'create', 'keep.list', REPORT, SEAL])

    def test_local_payload_change_prevents_writes(self):
        (self.root / REPORT).write_bytes(b'tampered')
        with self.assertRaises(ValueError):
            self.publish()
        self.assertEqual(self.writes, [])
