# Building and publishing

[中文](build.md)

## Local builds

Use Python 3.15 to match CI. Preview in a separate worktree. The download script pins the Linux amd64 version of mihomo and its SHA-256. Supply the appropriate binary on other platforms.

```bash
python tools/gen_rulesets.py --report validation.json
bash tools/download_mihomo.sh
python tools/gen_rulesets.py --write --mihomo ./mihomo --source-cache .source-cache --source-report source-status.json --report validation.json
python tools/source_status.py source-status.json --markdown source-status.md
python tools/gen_diff.py --pre HEAD --out diff.json --md DIFF.md
```

`--write` updates local rules. Without `--mihomo`, generation skips `.mrs` and uses the official text domain source for Cats. With mihomo, all four MRS files compile before replacement. Unchanged rules keep their timestamps. Successful checks update each source's timestamp. See [sources](sources.md), [fallbacks](../../tools/SOURCE_CACHE.md) and [offline tests](../../tools/tests/README.md).

## Releases

[Generation](../../.github/workflows/gen-rulesets.yml) runs at minute 7 of each hour, on `upstream-release` events, on selected pushes to `main` and on manual dispatch. The read-only build and publication run separately. If a concurrent commit conflicts only with cache or status files, the [commit helper](../../tools/publish_rulesets.py) regenerates once on the new main. A conflict in generated rules stops publication.

Manual files under `Surge/Ruleset`, `Surge/Module`, `Surge/Advertising`, `Mihomo/Ruleset` and `Mihomo/Advertising` ship alongside generated files. `Special`, `Custom`, `Comics` and `Japan` remain manual. GitHub uses the fixed `latest` tag. The [CNB workflow](../../.github/workflows/sync-cnb.yml) mirrors the branch and release assets. See [download paths](../usage/downloads.md).

### Interrupted uploads

The [publisher](../../tools/publish_release.py) checks `HEAD`, remote `main` and the tracked file list. The previous tag must be an ancestor of the new source. A lease protects `latest` against concurrent movement. To retire a file, the publisher checks its unique path at the previous tag, SHA-256 and asset ID. Unknown assets, conflicting replacements, unrelated asset changes or ref drift stop the run for inspection.

Each asset gets up to three attempts with delays of two and four seconds. Remote reads also get up to three attempts. The publisher removes the old asset by ID and uploads by name without overwriting. After a timeout or failure it checks the remote state and SHA-256 before retrying. It skips successful writes and can remove an empty `starter` by its checked ID. Only after verifying the payload does it publish `snapshot-manifest.json` and verify the full inventory again.

Fixed URLs can be temporarily unavailable during replacement. Exhausted retries fail the job. CNB accepts only a verified snapshot. Inspect the failed step, current `main`, `latest` and asset differences. The next normal build reconciles missing files. If `main` advanced, use the new batch and its own manifest. Run `python -m unittest discover -s tools/tests -p test_publish_release.py` for offline recovery tests.

## Changelogs

The [Surge changelog](../../Surge/Changelog/readme.md) covers seven days of [Telegram announcements](https://t.me/SurgeTestFlightFeed). The [Mihomo changelog](../../Mihomo/Changelog/readme.md) covers seven days of [Alpha commits](https://github.com/MetaCubeX/mihomo/tree/Alpha). [docs_watch.py](../../tools/docs_watch.py) refreshes them hourly and reuses translations from `translations.json`. Replace old `Surge/Docs/` and `Mihomo/Docs/` raw links with `Changelog/` links.

## Dependencies

Python tools use the standard library. Check the Linux amd64 SHA-256 and regenerate rules when changing the [pinned binary](../../tools/download_mihomo.sh). [Dependabot](../../.github/dependabot.yml) checks Actions daily, grouping patch and minor updates. Actions are pinned by full commit with version comments.

[Validation](../../.github/workflows/dependency-validation.yml) runs offline tests, compilation checks and an MRS build. [Automatic merging](../../.github/scripts/dependabot_merge.py) requires a verified bot signature, a patch or minor update and passing checks on the current tip. Review major and unverifiable updates manually.
