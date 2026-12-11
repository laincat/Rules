"""发布重试：只在缓存冲突时重生成，碰规则产物就直接失败。"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish_rulesets as publish_rulesets  # noqa: E402
from publish_rulesets import PublishError, is_cache_path  # noqa: E402

PATHS = [".source-cache", "source-status.json", "source-status.md",
         "Surge/Ruleset", "Surge/Advertising", "Mihomo/Ruleset", "Mihomo/Advertising"]


# 固定 core.autocrlf：本机全局配置开它时，检出会写 CRLF，让缓存文件凭空产生差异。
GIT = ["git", "-c", "core.autocrlf=false", "-c", "core.safecrlf=false"]


def git_in(cwd, *args):
    return subprocess.run([*GIT, *args], cwd=cwd, check=True,
                          capture_output=True, text=True)


def run_git(cwd, *args):
    return git_in(cwd, *args).stdout


def head_of(cwd, ref="HEAD"):
    return run_git(cwd, "rev-parse", ref).strip()


class Repository:
    """一次性的 origin + 两个工作副本，用来制造真实的分支前进/冲突。"""

    def __init__(self, root):
        self.root = Path(root)
        self.origin = self.root / "origin.git"
        subprocess.run([*GIT, "init", "-q", "--bare", "-b", "main", str(self.origin)],
                       check=True, capture_output=True)
        self.work = self.root / "work"
        subprocess.run([*GIT, "clone", "-q", str(self.origin), str(self.work)],
                       check=True, capture_output=True)
        self.configure(self.work)
        (self.work / ".source-cache").mkdir()
        (self.work / "Surge" / "Ruleset").mkdir(parents=True)
        self.write(self.work, ".source-cache/a.json", '{"v": 0}\n')
        self.write(self.work, "source-status.json", '{"ok": true}\n')
        self.write(self.work, "Surge/Ruleset/AI.list", "initial\n")
        run_git(self.work, "add", "-A")
        run_git(self.work, "commit", "-q", "-m", "初始产物")
        run_git(self.work, "push", "-q", "-u", "origin", "main")
        # 另一个「同时跑着的那一轮」的工作副本
        self.other = self.root / "other"
        subprocess.run([*GIT, "clone", "-q", str(self.origin), str(self.other)],
                       check=True, capture_output=True)
        self.configure(self.other)

    def configure(self, repo):
        run_git(repo, "config", "user.name", "test")
        run_git(repo, "config", "user.email", "test@example.com")
        run_git(repo, "config", "core.autocrlf", "false")

    def write(self, repo, path, text):
        target = Path(repo) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)

    def read(self, repo, path):
        return (Path(repo) / path).read_text(encoding="utf-8")

    def other_pushes(self, files, message="另一轮生成"):
        for path, text in files.items():
            self.write(self.other, path, text)
        run_git(self.other, "add", "-A")
        run_git(self.other, "commit", "-q", "-m", message)
        run_git(self.other, "push", "-q", "origin", "main")


class CacheConflictRetryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repository(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.original = os.getcwd()

    def tearDown(self):
        os.chdir(self.original)

    def test_retry_rebuilds_on_new_head_and_keeps_other_changes_out(self):
        """冲突只在缓存：重生成一次后成功，且提交里不含别人的改动。"""
        self.repo.other_pushes({".source-cache/a.json": '{"v": "other"}\n',
                                "source-status.json": '{"ok": "other"}\n'})
        other_head = head_of(self.repo.origin, "main")

        # 本轮：自己的缓存快照 + 自己的规则产物
        self.repo.write(self.repo.work, ".source-cache/a.json", '{"v": "ours"}\n')
        self.repo.write(self.repo.work, "Surge/Ruleset/AI.list", "ours\n")
        regen_calls = []

        def regen():
            regen_calls.append(1)
            self.repo.write(self.repo.work, ".source-cache/a.json", '{"v": "regen"}\n')
            self.repo.write(self.repo.work, "Surge/Ruleset/AI.list", "regen\n")

        os.chdir(self.repo.work)
        result = publish_rulesets.publish(PATHS, "自动刷新规则集", "main", regen, log=lambda *_: None)

        self.assertTrue(result["changed"])
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(len(regen_calls), 1, "缓存冲突应只重生成一次")

        # 别人的提交是祖先，没有被折叠进我们的提交
        run_git(self.repo.origin, "merge-base", "--is-ancestor", other_head, "main")
        committed = run_git(self.repo.origin, "show", "--name-only", "--format=", "main")
        self.assertEqual(sorted(committed.split()),
                         [".source-cache/a.json", "Surge/Ruleset/AI.list"])
        # 别人写的 source-status.json 原样留在树上，我们没覆盖、也没带走
        self.assertEqual(self.repo.read(self.repo.work, "source-status.json"),
                         '{"ok": "other"}\n')
        self.assertEqual(run_git(self.repo.origin, "show", "main:source-status.json"),
                         '{"ok": "other"}\n')

    def test_no_diff_stale_checkout_rebuilds_and_publishes_current_tree(self):
        self.repo.other_pushes({"Surge/Module/replacement.sgmodule": "current\n"})
        regen_calls = []
        os.chdir(self.repo.work)

        def regen():
            regen_calls.append(head_of(self.repo.work))

        result = publish_rulesets.publish(PATHS, "生成", regen=regen, log=lambda *_: None)
        self.assertFalse(result["changed"])
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(regen_calls, [head_of(self.repo.origin, "main")])
        self.assertEqual(head_of(self.repo.work), head_of(self.repo.origin, "main"))
        self.assertEqual(self.repo.read(self.repo.work, "Surge/Module/replacement.sgmodule"), "current\n")

    def test_no_diff_stale_checkout_without_regeneration_fails_closed(self):
        self.repo.other_pushes({"Surge/Module/replacement.sgmodule": "current\n"})
        os.chdir(self.repo.work)
        output = self.repo.root / "github-output"
        code = publish_rulesets.main([
            "--message", "生成", "--paths", *PATHS, "--github-output", str(output),
        ])
        self.assertEqual(code, 2)
        self.assertIn("publishable=false", output.read_text())
        self.assertNotEqual(head_of(self.repo.work), head_of(self.repo.origin, "main"))

    def test_rule_artifact_conflict_fails_without_retry(self):
        """冲突碰到规则产物：不重试，列出路径，远端不动。"""
        self.repo.other_pushes({"Surge/Ruleset/AI.list": "theirs\n"})
        before = head_of(self.repo.origin, "main")
        self.repo.write(self.repo.work, "Surge/Ruleset/AI.list", "ours\n")
        regen_calls = []

        def regen():
            regen_calls.append(1)

        os.chdir(self.repo.work)
        with self.assertRaises(PublishError) as caught:
            publish_rulesets.publish(PATHS, "自动刷新规则集", "main", regen, log=lambda *_: None)

        self.assertEqual(regen_calls, [], "规则产物冲突不允许重生成")
        self.assertIn("Surge/Ruleset/AI.list", caught.exception.paths)
        self.assertEqual(head_of(self.repo.origin, "main"), before)

    def test_retry_exhausted_exits_non_zero(self):
        """重生成后仍然冲突：只重试一次，随后非零退出。"""
        self.repo.other_pushes({".source-cache/a.json": '{"v": "other0"}\n'})
        self.repo.write(self.repo.work, ".source-cache/a.json", '{"v": "ours"}\n')
        self.repo.write(self.repo.work, "Surge/Ruleset/AI.list", "ours\n")
        counter = self.repo.root / "regen-count"
        # 重生成命令：模拟「又来了一轮」，让缓存文件再次冲突，然后写自己的产物
        regen = self.repo.root / "regen.py"
        regen.write_text(
            "import subprocess, sys\n"
            "from pathlib import Path\n"
            "counter = Path(sys.argv[1]); other = Path(sys.argv[2])\n"
            "n = int(counter.read_text()) + 1 if counter.exists() else 1\n"
            "counter.write_text(str(n))\n"
            # 模拟「又来了一轮」：先把缓存改动推上去，再写我们自己的产物
            "(other / '.source-cache' / 'a.json').write_text('{\"v\": \"other%d\"}\\n' % n)\n"
            "git = ['git', '-c', 'core.autocrlf=false']\n"
            "subprocess.run(git + ['commit', '-qam', '又一轮'], cwd=other, check=True)\n"
            "subprocess.run(git + ['push', '-q', 'origin', 'main'], cwd=other, check=True)\n"
            "Path('.source-cache/a.json').write_text('{\"v\": \"regen%d\"}\\n' % n)\n"
            "Path('Surge/Ruleset/AI.list').write_text('regen%d\\n' % n)\n",
            encoding="utf-8")
        output = self.repo.root / "github-output"
        python = sys.executable.replace("\\", "/")

        os.chdir(self.repo.work)
        code = publish_rulesets.main([
            "--branch", "main",
            "--message", "自动刷新规则集",
            "--paths", *PATHS,
            "--regen-cmd", f'"{python}" "{regen}" "{counter}" "{self.repo.other}"',
            "--github-output", str(output),
        ])

        self.assertEqual(code, 2)
        self.assertEqual(int(counter.read_text()), 1, "最多只重生成一次")
        # 只接受重生成期间推上去的那一轮；我们自己的提交没有被推上去
        self.assertEqual(head_of(self.repo.origin, "main"), head_of(self.repo.other))
        self.assertNotIn("自动刷新规则集", run_git(self.repo.origin, "log", "--format=%s", "main"))
        self.assertIn("publishable=false", output.read_text())


class CachePathTests(unittest.TestCase):
    def test_only_bookkeeping_paths_are_retryable(self):
        for path in (".source-cache/a.json", "source-status.json", "source-status.md"):
            self.assertTrue(is_cache_path(path), path)
        for path in ("Surge/Ruleset/AI.list", "Mihomo/Ruleset/AI.mrs",
                     "Surge/Advertising/Advertising.IP.list", "tools/publish_rulesets.py"):
            self.assertFalse(is_cache_path(path), path)


if __name__ == "__main__":
    unittest.main()
