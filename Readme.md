# Laincat Rules

按客户端选择订阅。Surge 和 mihomo 使用不同格式，OxiDNS 目录提供独立的 Windows DNS 配置示例。

## 目录

| 客户端 | 规则与配置 | 更新日志 |
|---|---|---|
| [Surge](Surge/Readme.md) | [分流顺序](Surge/Ruleset/readme.md) · [去广告](Surge/Advertising/readme.md) · [功能模块](Surge/Module/readme.md) | [TestFlight 公告](Surge/Changelog/readme.md) |
| [mihomo](Mihomo/Readme.md) | [分流顺序](Mihomo/Ruleset/readme.md) · [去广告](Mihomo/Advertising/readme.md) · [配置示例](Mihomo/config.yaml) | [Alpha 提交](Mihomo/Changelog/readme.md) |
| [OxiDNS](OxiDNS/README.md) | [上游与缓存](docs/oxidns/plugins.md) · [验收与排障](docs/oxidns/checks.md) | 手动维护 |

## 规则集

- AI 和 Ozon 各订阅一对文件。Surge 使用 `.list` 域名主集和 `.Extra.list` 补集，mihomo 使用 `.mrs` 和 `.Extra.yaml`。
- 去广告提供六个分片。Surge 可直接订阅 [Advertising.sgmodule](https://github.com/laincat/Rules/releases/latest/download/Advertising.sgmodule)。另有 [红果](Surge/Advertising/readme.md) 和 [BilibiliPlus](Surge/Advertising/BilibiliPlus/readme.md) 的独立说明。
- `Special`、`Comics` 及 Surge 的 `Custom`、`Japan` 由人工维护。使用前检查策略名和[匹配顺序](Surge/Ruleset/readme.md#最佳先后顺序)。

### 下载

在 [GitHub Release](https://github.com/laincat/Rules/releases/latest) 或 [CNB 镜像](https://cnb.cool/laincat/Rules/-/releases) 按文件名下载。参阅[直链模板、整包与文件清单](docs/usage/downloads.md)。

### 数据来源

[来源与过滤规则](docs/maintenance/sources.md) · [最近一次生成状态](source-status.md) · [机器可读状态](source-status.json)

## 发布与更新

规则每小时检查一次，变化时滚动发布。[构建和发布流程](docs/maintenance/build.md) 说明自动触发条件及镜像行为。

## 更新日志维护

两端日志各保留最近七天。见[来源与翻译缓存](docs/maintenance/build.md#更新日志维护)。

## 本地构建

参阅[本地构建命令](docs/maintenance/build.md#本地构建)、[来源回退](tools/SOURCE_CACHE.md)和[测试说明](tools/tests/README.md)。

## 依赖维护

[mihomo 版本与 Actions 更新](docs/maintenance/build.md#依赖维护)

## 许可

本仓库未附统一 LICENSE。规则和模块各自遵循上游许可，使用前请查阅对应来源。
