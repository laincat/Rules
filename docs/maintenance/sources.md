# 来源与过滤规则

[生成器](../../tools/gen_rulesets.py)列出各来源 URL 和最低条数。[来源状态](../../source-status.md)区分新数据、逐源回退和整组沿用。返回 HTTP 200 的正文也要通过格式、语义和条数检查。

## AI 与 Ozon

- AI 汇总 MetaCubeX 展开的 `category-ai-chat-!cn`、Sukka AI 和 Voice IP、Rabbit-Spec、ACL4SSR、iplist AI 域名、viewer12 OverseasAI 和 Kelee。iplist 的 AI 组只取域名。规则排除 `deepseek.com`、`pool.ntp.org` 和过宽的 AS13335、AS20473。
- CI 用临时 mihomo HTTP provider 和 `clash.meta` UA 下载 Kelee Clash 与 Loon 文件。控制器仅在回环地址监听，不开启 DNS 或 TUN。本地未传 `--mihomo` 时用 Python 和相同 UA。Clash 仅补域名，排除 `developer.amd.com.cn`。Loon 仅补经过审核的 ChatGPT WebPubSub 和 Antigravity 更新器两条 `AND`。共享云域名不会整域加入，Kelee 的关键词和 IP 不合入。
- Ozon 使用静态基线和 iplist 俄罗斯站的 `ozon.ru` 域名，排除跨站的 `m.wildberries.ru`。CIDR 来自 RIPEstat 的 AS44386 和 AS207986 宣告前缀。
- [Cindy 端点](../../Surge/Ruleset/readme.md#cindy-端点)按官方清单及公共 DoH 核对，由人工维护。

## 去广告

[SKK](https://github.com/SukkaW/Surge) 六个已编译分片决定处置策略。两端共享关键词、通配和清洗后的通用分片。Cats 的 Surge 文件为两端提供关键词和通配。域名增量分开计算，Surge 取 Cats Surge 文件，mihomo 取 Cats MRS。未传 `--mihomo` 时才用 `adrules_domainset.txt`。两个域名来源分别扣除 SKK 已收录的同名条目，再添加 AWAvenue 缺口。

`Drop` 保留遥测处置。其他分片应用 Cats `dns-allowlist` 与公共后缀保护。只有域名分片额外使用 [Sukka 的 PREDEFINED_WHITELIST](https://github.com/SukkaW/Surge/blob/master/Build/constants/reject-data-source.ts) 和红果图片例外。先删除误拦受保护子域的父后缀，再做包含收敛，避免误删其他应拦子域。未转换的 Cats 正则与通配写入校验报告。

[下载清单](../usage/downloads.md) · [构建](build.md) · [缓存与回退](../../tools/SOURCE_CACHE.md)
