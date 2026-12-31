"""Resume the fixed latest release using observed GitHub state, sealing it last."""
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import time

import release_snapshot as snapshot
import release_table

TAG = 'refs/tags/latest'
ROOTS = ('Surge/Advertising', 'Surge/Ruleset', 'Surge/Module', 'Mihomo/Advertising', 'Mihomo/Ruleset')
EXTRAS = {'rulesets.tar.gz', 'modules.tar.gz', 'source-status.json', 'source-status.md'}
MARKER = snapshot.MANIFEST
ATTEMPTS = 3
COMMAND_ERRORS = (subprocess.CalledProcessError, subprocess.TimeoutExpired)


def command(*args):
    return subprocess.check_output(args, timeout=90)


def read_remote(*args):
    # Read failures are not evidence of an absent asset. Never retry a write here.
    for attempt in range(1, ATTEMPTS + 1):
        try:
            return command(*args)
        except COMMAND_ERRORS:
            if attempt == ATTEMPTS:
                raise
            time.sleep(2 ** attempt)


def refs():
    lines = read_remote('git', 'ls-remote', '--refs', 'origin', 'refs/heads/main', TAG).decode().splitlines()
    remote = {ref: sha for sha, ref in (line.split() for line in lines)}
    return remote['refs/heads/main'], remote.get(TAG)


def release(repo):
    # An API error must never be interpreted as an empty repository.
    rows = json.loads(read_remote('gh', 'api', f'repos/{repo}/releases?per_page=2'))
    if not isinstance(rows, list) or len(rows) > 1:
        raise ValueError('expected a single rolling release')
    if not rows:
        return None
    item = rows[0]
    if item['tag_name'] != 'latest' or item['draft'] or item['prerelease'] or item.get('immutable') or not item['id']:
        raise ValueError('unexpected rolling release')
    return item


def matches(asset, digest):
    return bool(asset and asset['state'] == 'uploaded' and asset['digest'] == 'sha256:' + digest)


def identity(asset):
    # Ignore counters such as download_count, which change independently.
    if asset:
        return asset['id'], asset['state'], asset.get('digest')


def verify_retired(tag, assets, names):
    if not names:
        return
    if not tag:
        raise ValueError('no previous tree for cleanup')
    paths = command('git', 'ls-tree', '-rz', '--name-only', tag, '--', *ROOTS).decode().split('\0')
    for name in names:
        old = [p for p in paths if Path(p).name == name and name != 'readme.md']
        if len(old) != 1 or not matches(assets[name], snapshot.sha(command('git', 'show', tag + ':' + old[0]))):
            raise ValueError('refusing to remove unrecognized asset: ' + name)


class Publisher:
    def __init__(self, repo, source, directory):
        self.repo = repo
        self.source = source
        self.directory = directory
        main, self.tag = refs()
        if main != source:
            raise ValueError('main advanced before publication')
        if self.tag and self.tag != source:
            command('git', 'merge-base', '--is-ancestor', self.tag, source)
        self.item = release(repo)
        if self.item and not self.tag:
            raise ValueError('existing release without latest tag')
        self.assets = snapshot.assets_by_name(self.item) if self.item else {}

    def guard(self):
        if refs() != (self.source, self.tag):
            raise ValueError('main or latest changed during publication')

    def refresh(self, changing=None):
        item = release(self.repo)
        if not item or item['id'] != self.item['id']:
            raise ValueError('release changed during publication')
        assets = snapshot.assets_by_name(item)
        for name in self.assets.keys() | assets.keys():
            if name != changing and identity(assets.get(name)) != identity(self.assets.get(name)):
                raise ValueError('concurrent asset change: ' + name)
        self.item, self.assets = item, assets
        self.guard()

    def reconcile(self, name, digest):
        """Delete only a pinned ID. Never clobber a name on an uncertain retry."""
        initial = identity(self.assets.get(name))
        for attempt in range(1, ATTEMPTS + 1):
            self.refresh(name)
            current = self.assets.get(name)
            if digest is not None and matches(current, digest):
                return
            if current:
                starter = current['state'] == 'starter' and current.get('size') == 0 and not current.get('digest')
                uploaded = current['state'] == 'uploaded' and re.fullmatch('sha256:[0-9a-f]{64}', current.get('digest') or '')
                if identity(current) != initial or not (starter or uploaded):
                    raise ValueError('refusing to replace changed asset: ' + name)
                if not isinstance(current['id'], int) or current['id'] <= 0:
                    raise ValueError('invalid asset ID')
                try:
                    command('gh', 'api', '-X', 'DELETE', f"repos/{self.repo}/releases/assets/{current['id']}")
                except COMMAND_ERRORS:
                    print(f'{name}: delete result uncertain, checking GitHub', flush=True)
                self.refresh(name)
            if name not in self.assets:
                if digest is None:
                    return
                path = self.directory / name
                if snapshot.sha(path.read_bytes()) != digest:
                    raise ValueError('local file changed: ' + name)
                print(f'{name}: upload {attempt}/{ATTEMPTS}', flush=True)
                try:
                    command('gh', 'release', 'upload', 'latest', str(path), '--repo', self.repo)
                except COMMAND_ERRORS:
                    print(f'{name}: upload result uncertain, checking GitHub', flush=True)
                self.refresh(name)
                observed = self.assets.get(name)
                if matches(observed, digest):
                    return
                # A GitHub 502 may leave an empty starter under the submitted name.
                if observed and observed['state'] == 'starter':
                    initial = identity(observed)
            if attempt < ATTEMPTS:
                time.sleep(2 ** attempt)
        raise RuntimeError('remote verification failed after bounded retries: ' + name)

    def publish(self, raw):
        manifest = json.loads(raw)
        if manifest['source_sha'] != self.source:
            raise ValueError('snapshot source is not HEAD')
        wanted = manifest['files']
        local = {p.name: {'digest': 'sha256:' + snapshot.sha(p.read_bytes())} for p in self.directory.iterdir()}
        snapshot.validate_metadata(raw, local)
        retired = self.assets.keys() - wanted.keys() - {MARKER}
        verify_retired(self.tag, self.assets, retired)
        for name in sorted(retired):
            self.reconcile(name, None)
        if self.tag != self.source:
            if self.item:
                self.refresh()
            else:
                self.guard()
            command('git', 'push', '--no-follow-tags', f'--force-with-lease={TAG}:{self.tag or ""}',
                    'origin', f'{self.source}:{TAG}')
            self.tag = self.source
        if not self.item:
            self.guard()
            command('gh', 'release', 'create', 'latest', '--verify-tag', '--repo', self.repo,
                    '--title', '最新规则集（滚动更新）', '--notes', '', '--latest')
            self.item = release(self.repo)
            if not self.item or self.item['assets']:
                raise ValueError('unexpected release after creation')
        self.refresh()
        for name, digest in sorted(wanted.items()):
            if not matches(self.assets.get(name), digest):
                self.reconcile(name, digest)
        self.refresh()
        snapshot.validate(manifest, {**self.assets, MARKER: {}})
        if not all(matches(self.assets[n], d) for n, d in wanted.items()):
            raise ValueError('payload not fully uploaded')
        self.reconcile(MARKER, snapshot.sha(raw))
        self.refresh()
        snapshot.validate_metadata(raw, self.assets)
        print('Verified published release metadata:', self.source, flush=True)


def main(directory, paths):
    repo = os.environ['GITHUB_REPOSITORY']
    source = command('git', 'rev-parse', 'HEAD').decode().strip()
    raw = (directory / MARKER).read_bytes()
    tracked = command('git', 'ls-tree', '-rz', '--name-only', source, '--', *ROOTS).decode().split('\0')
    expected = {Path(p) for p in tracked if p and not p.endswith('/readme.md')}
    if (set(paths) != expected or len({p.name for p in paths}) != len(paths)
            or set(json.loads(raw)['files']) != {p.name for p in paths} | EXTRAS):
        raise ValueError('staged files do not match tracked release inventory')
    command('git', 'diff', '--exit-code', '--quiet', source, '--', *ROOTS, 'source-status.md', 'source-status.json')
    publisher = Publisher(repo, source, directory)
    publisher.publish(raw)
    notes = release_table.render(repo, publisher.item['assets'], paths)
    if (publisher.item.get('body') or '').replace('\r', '').rstrip('\n') != notes:
        body = publisher.item.get('body')
        publisher.refresh()
        if publisher.item.get('body') != body:
            raise ValueError('release notes changed during publication')
        command('gh', 'api', '-X', 'PATCH', f"repos/{repo}/releases/{publisher.item['id']}", '-f', 'body=' + notes)
        publisher.refresh()
        if (publisher.item.get('body') or '').replace('\r', '').rstrip('\n') != notes:
            raise ValueError('release notes did not persist')


if __name__ == '__main__':
    main(Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]])
