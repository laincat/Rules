# OxiDNS 插件与上游

[配置说明](../../OxiDNS/README.md) · [插件](plugins.md) · [排障](troubleshooting.md) · [验收](checks.md)


## `query_recorder` — 观测

`observe_details: true` 会把请求快照、执行路径、最终响应都写进 SQLite，供 WebUI 按查询串查。保留 7 天，每小时清理一次。

代价要心里有数：`observe_details: true` 会把响应体也存下来。实测 7 天窗口下 `query-recorder.sqlite` 到过 **197 MB**。如果不在意逐条响应内容，把它关掉能省一个量级的空间。

## `ip_select` — 响应 IP 测速优选

```yaml
selection_mode: background     # 冷查询不等测速
probe_methods: ["ping"]        # 只用 ICMP
probe_timeout: 350             # 单次探测超时
top_n: 1                       # 收敛到 1 个 IP
dnssec_policy: reorder_only    # 有签名时只排序不删
cache: { size: 8192, ttl: 1800, failure_ttl: 60 }
```

- **`background`**：冷查询把上游返回的完整 A/AAAA 集合直接给客户端，测速在后台异步跑、结果写进探测缓存；**下一次**命中缓存时才按延迟收敛成 `top_n` 个。首包快、后续准。
  对比 `best_within_budget`：那个模式每次冷查询都阻塞到测速出结果，实测把单次 DNS 拖到 200~400ms。
- 本配置的 `probe_methods` 只用 `ping`，见[排障案例 1](troubleshooting.md)。
- **`probe_timeout: 350`**：国内 CDN 节点超过 350ms 没有优选价值，压短避免个别异常节点拖死尾延迟。
- **`cache.ttl: 1800`**：探测结果存 30 分钟。Windows 下 `ping` 是真起子进程，TTL 太短会反复拉起。
- **`failure_ttl: 60`**：失败的探测也缓存 60 秒，避免对坏 IP 反复重试。

## `dns_cache` — 缓存

```yaml
size: 16384
lazy_cache_ttl: 86400     # 乐观缓存
short_circuit: true
cache_negative: true
max_negative_ttl: 60
```

- **`lazy_cache_ttl: 86400`**：条目过了原始 TTL 不立刻丢，继续保留并在后台异步刷新。发给客户端的 TTL 取 `min(lazy_cache_ttl, 原始 TTL)`，所以客户端看到的仍是上游原本那个短 TTL，不会被动拿到 24 小时有效期的旧地址。
- **`cache_negative` + `max_negative_ttl: 60`**：`NXDOMAIN`/`NODATA` 也缓存，但最多 60 秒。
- 未设置 `min_positive_ttl`，见[排障案例 2](troubleshooting.md)。

## `alidns_encrypted` / `dnspod_encrypted` — 四路上游

| 组 | 上游 | 组内并发 | `dial_addr` |
| --- | --- | --- | --- |
| alidns | `quic://dns.alidns.com:853`（DoQ）<br>`h3://dns.alidns.com/dns-query`（DoH3） | 2 | `223.5.5.5` / `223.6.6.6` |
| dnspod | `tls://dot.pub:853`（DoT）<br>`https://doh.pub/dns-query`（DoH） | 2 | `1.12.12.12` / `120.53.53.53` |

组内靠 `forward.concurrent: 2` 并发，组间靠 `fast_fallback.always_standby: true` 同时起跑，叠起来就是 4 路。

各上游使用 `dial_addr` 的原因见[排障案例 3](troubleshooting.md)。绑 IP 后 TLS 仍按 `addr` 里的主机名做 SNI 和证书校验，安全性不打折。

`response_selection: balanced` 管的是**同一组内**怎么挑：优先采纳带有效地址的完整答案；只有遇到 `NXDOMAIN`/`NODATA` 时才多等 100ms，防止单个上游误报把域名判死。

`enable_pipeline` 控制 DoT 是否走 RFC 7766 流水线复用。本配置设为 `false`，见[排障案例 4](troubleshooting.md)。

**`SERVFAIL`/`REFUSED`/`FORMERR`/`NOTIMP` 才 drop 并换上游**；`NXDOMAIN` 和 `NOERROR/NODATA` 是有效结果，必须保留——否则一个真实不存在的域名会触发四路重复查询。

## `fast_fallback` — 并发与采纳

```yaml
threshold: 100
always_standby: true
```

`always_standby: true` 下**没有主备之分**，两组 t=0 同时发起。

`threshold` 容易被误读——它不是"备用通道的启用延迟"，而是**一个偏向 alidns 的采纳窗口**：

- dnspod 在 100ms 内先返回 → 答案先暂存，**不立即采纳**
- 这 100ms 内 alidns 回来 → 用 alidns
- 超过 100ms → 启用暂存的 dnspod 结果

国内加密 DNS 正常响应普遍 < 40ms，所以这个窗口基本不会触发。想要完全对等的竞速就把 `threshold` 设 `0`（OxiDNS 支持且有测试覆盖），代价是两组延迟接近时采纳结果会来回跳。

> `primary_path` / `secondary_path` 这两个 tag 名是早期主备模型的历史遗留，**不表示主备关系**。
