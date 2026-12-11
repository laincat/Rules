#!/usr/bin/env python3
"""把生成好的规则集提交并推上分支；分支已前进时基于新基线重生成。

生成数据是可丢弃的：分支在我们构建期间动了，正确答案是「在新基线上重跑一次」，
而不是手工合并缓存。所以：

* rebase 冲突**只**落在 `.source-cache/**` 与 `source-status.json` / `source-status.md`
  这类记账文件上时 —— 它们只是上一轮的来源快照，重置到新基线、重跑生成、再提交；
* 冲突只要碰到任何规则产物或别的文件 —— 立刻失败并列出路径，不重试、不吃掉这个错；
* 重生成最多一次，仍然冲突就非零退出，留给下一轮。

原先这段逻辑写在 gen-rulesets.yml 的 shell 里，缓存冲突每小时都会撞一次，
放在这里才有测试可跑。
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

# 只承载「上一轮生成了什么」的记账文件。冲突落在这些路径上意味着快照过期，
# 重新生成即可，不需要人合。
CACHE_PREFIXES = (".source-cache/",)
CACHE_FILES = ("source-status.json", "source-status.md")

# 初次尝试 + 最多一次重生成。
MAX_ATTEMPTS = 2
# 推送瞬时失败（网络）在单次尝试内的重试次数。
PUSH_TRIES = 3


class PublishError(RuntimeError):
    """发布无法安全完成；`paths` 是导致失败（或冲突）的路径。"""

    def __init__(self, reason, paths=()):
        super().__init__(reason)
        self.reason = reason
        self.paths = [str(path) for path in paths]


def is_cache_path(path):
    """该路径是否只是可重新生成的来源快照/状态报告。"""
    normalized = str(path).replace("\\", "/")
    while normalized.startswith("./"):
        normalized = normalized[2:]
    return (normalized in CACHE_FILES
            or any(normalized == prefix.rstrip("/") or normalized.startswith(prefix)
                   for prefix in CACHE_PREFIXES))


def git(args, check=True):
    return subprocess.run(["git", *args], check=check, capture_output=True, text=True)


def conflict_paths():
    """rebase 冲突中未合并的路径；读不到就返回空表（调用方按失败处理）。"""
    result = git(["diff", "--name-only", "--diff-filter=U", "--"], check=False)
    paths = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    if paths:
        return paths
    result = git(["ls-files", "-u"], check=False)
    paths = {line.split("\t", 1)[1].strip() for line in result.stdout.splitlines() if "\t" in line}
    return sorted(paths)


def stage_and_commit(paths, message):
    """暂存给定路径并提交；没有可提交内容时返回 False。"""
    existing = [path for path in paths if Path(path).exists()]
    if existing:
        git(["add", "-A", "--", *existing])
    if git(["diff", "--cached", "--quiet"], check=False).returncode == 0:
        return False
    git(["commit", "-q", "-m", message])
    return True


def push(branch, sleep=time.sleep):
    """推送 HEAD 到远端分支；瞬时失败重试，仍失败返回 False。"""
    for attempt in range(1, PUSH_TRIES + 1):
        if git(["push", "origin", f"HEAD:{branch}"], check=False).returncode == 0:
            return True
        if attempt < PUSH_TRIES:
            sleep(2 * attempt)
    return False


def rebuild(branch, regen, log):
    """丢弃本轮提交，重置到最新基线并重跑生成。"""
    if regen is None:
        raise PublishError(f"需要基于最新 origin/{branch} 重新生成，但没有提供重生成命令")
    git(["rebase", "--abort"], check=False)
    git(["reset", "--hard", f"origin/{branch}"])
    log(f"已重置到 origin/{branch}，重跑生成")
    regen()


def publish(paths, message, branch="main", regen=None, log=print):
    """提交、同步、推送；必要时（且仅必要时）基于新基线重生成一次。"""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        if not stage_and_commit(paths, message):
            # A no-diff build may have started from an earlier checkout (for
            # example, a rerun). It must not restore files retired on main.
            git(["fetch", "origin", branch])
            local = git(["rev-parse", "HEAD"]).stdout.strip()
            remote = git(["rev-parse", f"origin/{branch}"]).stdout.strip()
            if local == remote:
                log("规则集无变化")
                return {"changed": False, "attempts": attempt, "commit": None}
            if attempt < MAX_ATTEMPTS and regen is not None:
                rebuild(branch, regen, log)
                continue
            raise PublishError(f"无生成差异，但 HEAD 已落后 origin/{branch}；拒绝发布", [f"origin/{branch}"])

        git(["fetch", "origin", branch])
        rebase = git(["rebase", f"origin/{branch}"], check=False)
        if rebase.returncode != 0:
            conflicts = conflict_paths()
            if attempt < MAX_ATTEMPTS and conflicts and all(is_cache_path(path) for path in conflicts):
                log("缓存文件与 origin/%s 冲突，按「重新生成」处理: %s"
                    % (branch, ", ".join(conflicts)))
                rebuild(branch, regen, log)
                continue
            git(["rebase", "--abort"], check=False)
            raise PublishError("rebase 冲突，本轮未发布", conflicts)

        if push(branch):
            commit = git(["rev-parse", "HEAD"]).stdout.strip()
            log(f"已推送 {commit[:8]} → origin/{branch}（第 {attempt} 次尝试）")
            return {"changed": True, "attempts": attempt, "commit": commit}

        if attempt < MAX_ATTEMPTS:
            log(f"推送被拒（origin/{branch} 已前进），基于最新基线重生成")
            rebuild(branch, regen, log)
            continue
        raise PublishError(f"推送失败：origin/{branch} 已前进，本轮未发布", [f"origin/{branch}"])

    raise PublishError("重试次数用尽，本轮未发布")


def write_output(path, values):
    if not path:
        return
    with open(path, "a", encoding="utf-8") as handle:
        for key, value in values.items():
            handle.write(f"{key}={value}\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description="提交并推送生成的规则集")
    parser.add_argument("--branch", default="main")
    parser.add_argument("--message", required=True, help="提交说明")
    parser.add_argument("--paths", nargs="+", required=True, help="要提交的路径")
    parser.add_argument("--regen-cmd", default=None,
                        help="冲突只在缓存文件上时，重跑生成用的 shell 命令")
    parser.add_argument("--github-output", default=None, help="写入 changed=/publishable= 的文件")
    args = parser.parse_args(argv)

    def regen():
        result = subprocess.run(["bash", "-c", args.regen_cmd], text=True)
        if result.returncode != 0:
            raise PublishError(f"重生成失败，退出码 {result.returncode}")

    try:
        result = publish(args.paths, args.message, args.branch,
                         regen if args.regen_cmd else None)
    except PublishError as error:
        print(f"发布失败：{error.reason}", file=sys.stderr)
        for path in error.paths:
            print(f"  冲突/受阻路径: {path}", file=sys.stderr)
        write_output(args.github_output, {"changed": "false", "publishable": "false"})
        return 2

    write_output(args.github_output, {
        "changed": "true" if result["changed"] else "false",
        "publishable": "true",
    })
    if result["commit"]:
        write_output(args.github_output, {"commit": result["commit"]})
    return 0


if __name__ == "__main__":
    sys.exit(main())
