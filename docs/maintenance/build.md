# 构建和发布流程

## 本地构建

Python 3.13 与 CI 一致。先在独立工作树运行预览。下载脚本固定 Linux amd64 版本和 SHA-256，其他平台需要提供对应的 mihomo 可执行文件。

```bash
python tools/gen_rulesets.py --report validation.json
bash tools/download_mihomo.sh
python tools/gen_rulesets.py --write --mihomo ./mihomo --source-cache .source-cache --source-report source-status.json --report validation.json
python tools/source_status.py source-status.json --markdown source-status.md
python tools/gen_diff.py --pre HEAD --out diff.json --md DIFF.md
```

`--write` 刷新本地规则。未传 `--mihomo` 时跳过 `.mrs`，Cats 改用官方文本域名源。提供核心时，四份 MRS 在替换前全部编译完成。正文相同的规则保留原时间戳，逐源成功时间照常更新。详见[来源与过滤](sources.md)、[回退](../../tools/SOURCE_CACHE.md)和[离线测试](../../tools/tests/README.md)。

## 发布与更新

[gen-rulesets.yml](../../.github/workflows/gen-rulesets.yml) 每小时第 7 分钟检查，另接收 `upstream-release` 仓库事件和手动运行。推送到 `main` 的相关工具改动及手工规则也会触发，范围见工作流 `paths`。只读构建与发布分离。若并发提交仅造成状态或缓存冲突，[发布脚本](../../tools/publish_rulesets.py)会基于新主线重算一次，规则产物冲突则停止。

`Surge/Ruleset`、`Surge/Module`、`Surge/Advertising`、`Mihomo/Ruleset`、`Mihomo/Advertising` 下的手工文件随规则一起发布。`Special`、`Custom`、`Comics` 和 `Japan` 保持手工内容。GitHub 使用固定 tag `latest`，按摘要更新变化附件，移除旧名，上传清单并核对元数据。[sync-cnb.yml](../../.github/workflows/sync-cnb.yml)负责分支镜像和 CNB 附件同步。参阅[下载路径](../usage/downloads.md)。

## 更新日志维护

[Surge 日志](../../Surge/Changelog/readme.md)汇总 Telegram [@SurgeTestFlightFeed](https://t.me/SurgeTestFlightFeed) 最近七天公告。[Mihomo 日志](../../Mihomo/Changelog/readme.md)汇总 [Alpha](https://github.com/MetaCubeX/mihomo/tree/Alpha) 最近七天提交。[docs_watch.py](../../tools/docs_watch.py)按小时刷新，复用各目录 `translations.json` 的译文。原 `Surge/Docs/` 与 `Mihomo/Docs/` 已移除，旧 Raw URL 无重定向，请改用 `Changelog/readme.md`。

## 依赖维护

Python 工具只用标准库。[下载脚本](../../tools/download_mihomo.sh)固定核心版本和 SHA-256，更换核心需要重新校验并生成规则。[Dependabot](../../.github/dependabot.yml)每天检查 GitHub Actions，patch 和 minor 分组，major 单列。Action 固定到完整提交并保留版本注释。

[PR 校验](../../.github/workflows/dependency-validation.yml)运行离线测试、编译检查及实际 MRS 编译。[Dependabot 自动合并](../../.github/scripts/dependabot_merge.py)只处理可验证的机器人签名、patch 或 minor 更新和最新提交通过校验的 PR。major 与无法验证的更新留给人工。
