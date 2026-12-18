# Test setup

Use Python 3.13, matching CI. From the repository root:

```sh
python -m venv .venv
. .venv/bin/activate
python -m unittest discover -s tools/tests -v
python -m unittest discover -s .github/scripts -v
```

Windows: activate with `.venv\Scripts\Activate.ps1` in PowerShell instead.
Run the generator in a disposable checkout for a [live build](../../docs/maintenance/build.md#本地构建). Compare the two platform reports, source statuses and all 20 generated files. Repeat with the same input bytes and a different timestamp. An unchanged rule file must keep its original bytes and modification time. Source timestamps can change after a successful fetch.

The offline tests cover Markdown links, changelog retention, provider formats, filtering, cache recovery and compiler failure. For client verification, use the pinned mihomo core to decode each domain MRS and load the configured providers. Check `ruleCount` for each provider. `mihomo -t` alone can pass even when a text source was treated as YAML and contributed zero rules. The Surge tests check file semantics and simulate module behavior without running an Apple device.
