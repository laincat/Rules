# Surge · Ruleset 目录

> `Advertising` / `AI` / `Ozon` 三套由 `tools/gen_rulesets.py` 自动生成
>（GitHub Actions `gen-rulesets.yml` 每小时检查），请勿手改。
> `Special` / `Custom` / `Comics` / `Japan` 为手工维护。
>
> 自动生成的 `AI` / `Ozon` 为**双文件**：`<Name>.list`（纯域名，走 `DOMAIN-SET`）
> 与 `<Name>.Extra.list`（非域名类型，走 `RULE-SET`）；`Advertising` 按
> SukkaW/Surge 的处置策略分片，见 [../Advertising/](../Advertising/)。

## 目录清单

| 文件 | 内容 | 建议策略 |
|---|---|---|
| `Special.list` | 手动置顶的特殊条目（游戏下载加速、Cindy 端点、国内白名单等，24 条） | `nProxy` |
| `Custom.list` | 手动自定义（Mastodon、Steam 下载分流等，4 条） | `Proxy` |
| `Ozon.list` | Ozon 电商域名，含静态基线和 iplist 域名 | `nProxy` |
| `Ozon.Extra.list` | 关键词和 RIPEstat 宣告前缀 | `nProxy` |
| `AI.list` | AI 服务域名，含 OpenAI、Claude、Gemini 和 Copilot | `Speed-US` |
| `AI.Extra.list` | 关键词、通配、出口 IP 与组合条件 | `Speed-US` |
| `Comics.list` | 漫画站（22 条） | `Proxy` |
| `Japan.list` | 日本站点的 DLSite / DMM 等（34 条） | `Speed-JP` |

当前条目数见 [Release 下载表](https://github.com/laincat/Rules/releases/latest)，来源见[过滤说明](../../docs/maintenance/sources.md)。

## Cindy 端点

Cindy 的端点没有现成上游，按官方下发的清单取全集（国内模式
`endpoint-manifest-cache.cn.json`、国际模式 `endpoint-manifest-cache.global.json`，
以及服务端动态下发的 `llm-api`），在 `Special.list` 用三条后缀覆盖，另加一条日志上报域：

| 规则 | 覆盖 | 实际承载 |
|---|---|---|
| `DOMAIN-SUFFIX,cindy.com.cn` | 登录（`auth` / `oauth-broker`）、设备互联（`device-link` / `agent-net` / `heartbeat`）、模型接入（`model-access` / `llm-api`）、插件与技能（`plugin` / `cindy-skill-hub` / `xd-skillhub`）、更新（`hotfix` / `mobile-update`）、存储（`oss` / `share`）、`voice` / `github` / `webhook` | 多数在腾讯 EdgeOne（`43.169.95.15`）；`cindy-skill-hub` / `share` / `llm-api` 在阿里云新加坡；`webhook` 在阿里云上海 |
| `DOMAIN-SUFFIX,cindy.app` | 群聊 `chat` 与四个频道长连接 `slack-` / `telegram-` / `feishu-` / `x-hook` | 阿里云新加坡 ALB（`8.219.202.173` / `8.222.152.122`） |
| `DOMAIN-SUFFIX,cindy.cn` | 官网与条款 / 隐私页 | 腾讯 EdgeOne 国内多线 |
| `DOMAIN-SUFFIX,cindy-sh-prod.cn-shanghai.log.aliyuncs.com` | 日志上报（不在 `cindy.*` 下，单独列出） | 阿里云上海 |

核对方式：2026-11-24 取两份清单全集，再用公共 DoH 的 A 记录确认落点；
`api.cindy.com.cn` 已无 A 记录，不再列出。

> ⚠️ `cindy.app` 与上面三个 `cindy.com.cn` 子域都在新加坡。走直连后如果群聊、
> 插件拉取或分享链接打不开，先怀疑这几条，改回代理再试；其余子域在境内。

## 引用格式：主文件用 `DOMAIN-SET`，Extra 用 `RULE-SET`

主文件（`AI.list` / `Ozon.list`）是**纯域名**，必须用 `DOMAIN-SET`；
`*.Extra.list` 是**完整规则行**（含 `DOMAIN-KEYWORD`、`IP-CIDR`、`IP-ASN`），必须用 `RULE-SET`。
去广告的分片引用见下方示例。
按官方手册，两类集合都会在加载时预处理（域名编译进索引、>50 条 `IP-CIDR` 编译成
二进制库），所以主要收益是**语义正确**：把域名塞给 `RULE-SET`、或把完整规则行塞给
`DOMAIN-SET`，都会静默失效而不是报错。

```ini
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.Drop.list,REJECT-DROP,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.NoDrop.list,REJECT-NO-DROP,"update-interval=21600"
DOMAIN-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.Reject.list,REJECT,"update-interval=21600"
DOMAIN-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.RejectExtra.list,REJECT,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.NonIP.list,REJECT,extended-matching,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.IP.list,REJECT-DROP,"update-interval=21600"
DOMAIN-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/AI.list,Speed-US,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/AI.Extra.list,Speed-US,extended-matching,"update-interval=21600"
DOMAIN-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/Ozon.list,nProxy,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/Ozon.Extra.list,nProxy,extended-matching,"update-interval=21600"
```

## 最佳先后顺序

规则自上而下求值，**命中即停**，所以顺序本身就是语义。
下面是按「 specificity 优先、成本靠后」原则排出的完整示例
（策略名 `nProxy` / `Proxy` / `Speed-US` / `Speed-JP` 按自己的配置改名）：

```ini
[Rule]
# 1 · 拦截类 —— pre-matching 让 REJECT 在预匹配阶段短路，不进入后续任何规则
#     顺序：drop 层 → no-drop 例外 → 通用域名 / 非 IP 层 → IP 层
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.Drop.list,REJECT-DROP,pre-matching,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.NoDrop.list,REJECT-NO-DROP,pre-matching,"update-interval=21600"
DOMAIN-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.Reject.list,REJECT,pre-matching,extended-matching,"update-interval=21600"
DOMAIN-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.RejectExtra.list,REJECT,pre-matching,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.NonIP.list,REJECT,pre-matching,extended-matching,"update-interval=21600"
# IP 分片条目带 no-resolve，不主动触发 DNS；匹配字面 IP / 已解析 IP，放在拦截层最后
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/Advertising.IP.list,REJECT-DROP,"update-interval=21600"

# 2 · 局域网 —— 字面 IP 本地查表，零 DNS 成本；放 GEOIP 之前省一次库查询
RULE-SET,LAN,nProxy,no-resolve

# 3 · 手动置顶 —— 特异性最高的规则必须早于任何宽泛集合，否则会被提前吞掉
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/Special.list,nProxy,extended-matching,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/Custom.list,Proxy,extended-matching,"update-interval=21600"

# 4 · 垂直场景 —— 域名 / 关键词 / IP 可能交叉，按期望策略确定优先级
DOMAIN-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/Ozon.list,nProxy,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/Ozon.Extra.list,nProxy,extended-matching,"update-interval=21600"
DOMAIN-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/AI.list,Speed-US,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/AI.Extra.list,Speed-US,extended-matching,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/Comics.list,Proxy,extended-matching,"update-interval=21600"
RULE-SET,https://raw.githubusercontent.com/laincat/Rules/main/Surge/Ruleset/Japan.list,Speed-JP,extended-matching,"update-interval=21600"

# 5 · 大而全的通用集合 —— 垂直规则之后，兜住剩余的国内外知名服务
RULE-SET,https://ruleset.skk.moe/List/non_ip/stream.conf,Proxy,extended-matching,"update-interval=21600"
RULE-SET,https://ruleset.skk.moe/List/non_ip/global.conf,Proxy,extended-matching,"update-interval=21600"
RULE-SET,https://ruleset.skk.moe/List/non_ip/domestic.conf,nProxy,extended-matching,"update-interval=21600"

# 6 · IP 兜底 —— GEOIP 需要解析 DNS，靠后放置；未解析的域名请求由 no-resolve 跳过
GEOIP,CN,nProxy

# 7 · FINAL 必须收尾 —— 配置合法性的硬要求；dns-failed 让解析失败也走兜底策略
FINAL,Proxy,dns-failed
```

## 顺序原则（为什么这样排）

| 层 | 原则 |
|---|---|
| 拦截类放最前 | `pre-matching` 在预匹配阶段生效，REJECT 家族专用；被拦请求不消耗后续规则 |
| `LAN` 早于 `GEOIP` | 两者都建议 `no-resolve`；对字面 IP 请求，LAN 是本地查表，比 GEOIP 库查询便宜 |
| `Special` / `Custom` 早于垂直集合 | 它们是「人工意图」，优先级高于任何自动维护的集合；被宽泛集合抢先命中就永远轮不到 |
| 垂直集合按意图排序 | `Ozon` / `AI` / `Comics` / `Japan` 的域名、关键词和 IP 可能交叉；同一请求命中多个集合时，前面的规则决定策略 |
| 通用集合在垂直之后 | Sukka 的 `global` / `domestic` 覆盖面大，先放会把垂直场景的边界域名提前吸走 |
| `GEOIP` 靠后 | 域名请求到这里才触发 DNS 解析；`no-resolve` 让「未解析就命中不了」的请求直接跳过 |
| `FINAL` 收尾 | 在所有具体规则后配置一条 `FINAL` 作为兜底，避免多条 FINAL 或在其后继续追加规则 |

## 参数速查

| 参数 | 作用 |
|---|---|
| `extended-matching` | 额外匹配 TLS SNI 与 HTTP Host，覆盖「直连 IP 但带 SNI」的请求。本目录集合建议全开 |
| `"update-interval=21600"` | 集合 6 小时更新一次（默认 86400 = 24h，负值禁用） |
| `no-resolve` | 域名请求跳过该规则而不触发 DNS。写在 `RULE-SET` 行上作用于集合内每条 IP 规则 |
| `pre-matching` | 仅顶层规则可用，策略必须是 REJECT 家族 |
| `dns-failed` | 仅 `FINAL`：DNS 解析失败时改用 FINAL 策略而不是报错 |

完整语义见 [Surge 官方手册](https://manual.nssurge.com/)。

