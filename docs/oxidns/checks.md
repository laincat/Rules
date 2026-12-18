# OxiDNS 验收与常见问题

[配置说明](../../OxiDNS/README.md) · [插件](plugins.md) · [排障](troubleshooting.md) · [验收](checks.md)

## 验收

```powershell
# 语法与插件依赖
.\oxidns.exe check -c .\config.yaml -d .

# 用支持指定端口的 dig（Windows 可用 WSL；须能访问该监听地址）
# 对尚未缓存且会被缓存的名称，连续发送两次相同的 A 查询
dig @127.0.0.1 -p 5335 www.bilibili.com. A
dig @127.0.0.1 -p 5335 www.bilibili.com. A

# 指标
curl.exe -u admin:<password> http://127.0.0.1:9199/api/metrics
```

结合查询记录和 `cache_hit_total{kind="fresh"}` 的前后变化确认未命中与随后命中；仅看延迟不能证明缓存命中。

重点看这几个计数器：

| 指标 | 健康值 |
| --- | --- |
| `cache_hit_total{kind="fresh"}` | 随查询量持续增长 |
| `cache_skip_total{reason="low_positive_ttl"}` | **必须为 0**（非 0 说明又配了 `min_positive_ttl`） |
| `ip_selector_probe_total{method="tcp:443"}` | **应不存在**（存在说明 TUN 污染回来了） |
| `network_upstream_pool_refresh_total{reason="ip_changed"}` | 不再增长 |
| `forward_upstream_error_total` | 0；单个上游持续非 0 就去 `probe upstream` 单独查它 |
| `cache_entry_count` | 不应长期贴边 `size` |

以下历史测量来自原配置维护者的同一台机器，不能用于推算其他设备的延迟。

| 指标 | 改前 | 改后 |
| --- | --- | --- |
| 平均单次 DNS 耗时 | 179.7 ms | — |
| 冷查询首包 | — | 40~98 ms |
| 二次查询（缓存 + `top_n:1`） | — | 0.35~0.42 ms |
| 缓存命中率 | 10.2%（13,417 / 131,517） | 短 TTL 域名全部命中 |
| 上游连接池重建 | 1,681 次 | 重载后不再增长 |

> `nslookup.exe` 在非 53 端口下受 TUN 影响可能报 `recvfrom: No error`，别据此判定 DNS 不通。用支持指定端口的客户端查询 `5335`，并结合查询记录及 metrics 检查。

单独验证某条上游（会按同样的 SNI / `dial_addr` 逻辑连接）：

```powershell
.\oxidns.exe probe upstream "quic://dns.alidns.com:853" --dial-addr 223.5.5.5 --timeout 2s
.\oxidns.exe probe upstream "tls://dot.pub:853" --dial-addr 1.12.12.12 --timeout 2s
```

---

## 常见问题

**改了 `[cache]` / `[telemetry]` / `[node]` 段没生效？**
这几段不支持热重载，必须重启进程。其余插件段用 `/api/reload` 即可。

**局域网客户端解析不了？**
按顺序查：防火墙放行 → 客户端确实填了 `5335`（不是 53）→ `Netstat` 确认 `0.0.0.0:5335` 在监听 → `query_recorder` 里有没有这条查询。

**只有 IPv4 客户端能用？**
是的，现在只监听 `0.0.0.0:5335`（IPv4）。纯 IPv6 客户端连不上，需要另加 `listen: "[::]:5335"` 的 server。注意 Windows 上同时绑 `0.0.0.0` 和 `[::]` 可能有冲突，加之前先验证。

**想加广告拦截 / 按域名分流？**
加 `adguard_rule` provider 或 `domain_set` + `qname` matcher，然后把规则**接进 `main`**。只加插件定义不放调用，是常见的"配了但没生效"。

**`ipset`/`nftset`/RouterOS 的示例能直接抄吗？**
不能。`ipset`/`nftset` 只在 Linux 可用，`ros_address_list`/`ros_route` 需要 RouterOS 环境。
