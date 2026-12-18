# 下载与订阅路径

文件名是 Release 附件名，不带目录前缀。`latest` 在 GitHub 上是滚动别名，在 CNB 上是固定 tag。

| 位置 | 模板 |
|---|---|
| GitHub 单文件 | `https://github.com/laincat/Rules/releases/latest/download/<文件名>` |
| GitHub Raw | `https://raw.githubusercontent.com/laincat/Rules/main/<仓库路径>` |
| CNB Raw | `https://cnb.cool/laincat/Rules/-/git/raw/main/<仓库路径>` |
| CNB 单文件 | `https://cnb.cool/laincat/Rules/-/releases/download/latest/<文件名>` |

## 订阅文件

- `Advertising.sgmodule`：Surge 去广告模块。其他模块见 [Surge 目录](../../Surge/Module/readme.md)。
- `HongGuo.sgmodule`：红果正式版，单独启用。`HongGuo.Diagnostic.sgmodule` 是临时诊断版，安装方法见 [红果说明](../../Surge/Advertising/readme.md)。
- `Advertising.Reject.list`、`Advertising.RejectExtra.list`：Surge 的两个域名分片，用 `DOMAIN-SET` 引用。
- `Advertising.Drop.list`、`Advertising.NonIP.list`、`Advertising.NoDrop.list`、`Advertising.IP.list`：Surge 完整规则行，用 `RULE-SET` 引用。
- `Advertising.Reject.mrs`、`Advertising.RejectExtra.mrs`：mihomo 的两个域名分片。
- `Advertising.Drop.yaml`、`Advertising.NonIP.yaml`、`Advertising.NoDrop.yaml`、`Advertising.IP.yaml`：mihomo 的完整规则行。
- `AI.list`、`AI.Extra.list`、`Ozon.list`、`Ozon.Extra.list` 与对应的 `.mrs`、`.Extra.yaml`：按 [mihomo](../../Mihomo/Ruleset/readme.md) 或 [Surge](../../Surge/Ruleset/readme.md) 说明选格式。

## 整包与清单

`rulesets.tar.gz` 包含 Surge 和 mihomo 的 Advertising 和 Ruleset 目录。`modules.tar.gz` 包含 `Surge/Module/`，不包含单独发布的 Advertising 模块。Release 还附带 `source-status.json`、`source-status.md` 和 `snapshot-manifest.json`。[快照工具](../../tools/release_snapshot.py)用不可变附件 ID 下载，并对照清单验证 SHA-256。
