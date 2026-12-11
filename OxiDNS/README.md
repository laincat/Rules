# OxiDNS · Windows 旁路由 DNS

跑在 Windows 上的 [OxiDNS](https://github.com/svenshi/oxidns) 实例配置。面向局域网提供 DNS：四路加密上游并发、响应 IP 测速优选、乐观缓存。

配置文件：[`config.yaml`](./config.yaml) ｜ 编写依据：**OxiDNS 1.7.1 (full)**

> 这里放的是**某台机器当前在跑的那一份**，不是通用模板。改之前先看好你装的版本支持哪些插件和字段。

---

## 它在这台机器上做什么

```
客户端 UDP/TCP :5335
      │
      ├─ query_recorder   记一笔（请求快照 + 执行路径 + 最终响应）
      ├─ ip_select        回程整形：按测到的延迟给 A/AAAA 排序裁剪
      ├─ dns_cache        命中即返回；未命中继续往下
      ├─ fast_fallback    两条分支 t=0 同时起跑
      │    ├─ alidns_path    DoQ ┐ concurrent: 2
      │    │                 DoH3┘
      │    └─ dnspod_path    DoT ┐ concurrent: 2
      │                      DoH ┘
      └─ 有响应 → accept ／ 无响应 → reject SERVFAIL
```

**任一时刻最多 4 条上游查询在飞**，先返回可采纳答案的那一路胜出，其余立即取消。管理面板 `TCP :9199`（HTTP Basic Auth）。

三个必须理解的执行顺序细节：

1. **`ip_select` 在 `dns_cache` 之前**。`ip_selector` 和 `query_recorder` 都实现了 `with_next`，属于回程处理器——先放行下游把完整响应灌进缓存，再在返回路上裁剪。反过来放，缓存里就只会剩 1 个 IP，后来者永远拿不到重新优选的机会。
2. **`query_recorder` 在最外层**，所以它记录的是客户端实际收到的、已经被 `ip_select` 裁剪过的那个响应。
3. **`dns_cache` 的 `short_circuit: true` 只截断它自己下游**，不会跳过前面的 `ip_select`。

---

## 上线前必须做的三件事

1. **换掉口令**。仓库里的 `api.http.auth.password: "xxx"` 是占位值，务必换成你自己的强密码，不要把真实值提交回仓库。
2. **配 TUN 排除**。如果 OxiDNS 跑在 Sparkle / Mihomo 的 TUN 后面，必须在 TUN 的 `route-exclude-address` 里排除引导 DNS 和上游 IP。**`config.yaml` 做不到这件事**，它里面的 `proxy: none` 只表示 OxiDNS 自己不起代理，不会改系统路由，也拦不住 TUN。
3. **限制监听面**。`0.0.0.0` 绑所有 IPv4 网卡。只需本机管理时，将 `api.http.listen` 改为 `127.0.0.1:9199`；确需远程管理时，不要把 HTTP Basic 管理口直接暴露到公网。DNS 的 `5335` 单独按需开放，仅允许可信来源。

校验：

```powershell
.\oxidns.exe check -c .\config.yaml -d .
.\oxidns.exe check -c .\config.yaml -d . --graph   # 顺带打印插件依赖图，确认调用链没接错
```

改动后热重载，不要重启：

```powershell
curl.exe -u admin:<password> -X POST http://127.0.0.1:9199/api/reload
```

通常 100~200ms 完成，进程不中断、在途连接不清空。

---

## 插件逐个说明

### `query_recorder` — 观测

`observe_details: true` 会把请求快照、执行路径、最终响应都写进 SQLite，供 WebUI 按查询串查。保留 7 天，每小时清理一次。

代价要心里有数：`observe_details: true` 会把响应体也存下来。实测 7 天窗口下 `query-recorder.sqlite` 到过 **197 MB**。如果不在意逐条响应内容，把它关掉能省一个量级的空间。

### `ip_select` — 响应 IP 测速优选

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
- **`probe_methods` 只能用 `ping`**，见下方「坑 1」。
- **`probe_timeout: 350`**：国内 CDN 节点超过 350ms 没有优选价值，压短避免个别异常节点拖死尾延迟。
- **`cache.ttl: 1800`**：探测结果存 30 分钟。Windows 下 `ping` 是真起子进程，TTL 太短会反复拉起。
- **`failure_ttl: 60`**：失败的探测也缓存 60 秒，避免对坏 IP 反复重试。

### `dns_cache` — 缓存

```yaml
size: 16384
lazy_cache_ttl: 86400     # 乐观缓存
short_circuit: true
cache_negative: true
max_negative_ttl: 60
```

- **`lazy_cache_ttl: 86400`**：条目过了原始 TTL 不立刻丢，继续保留并在后台异步刷新。发给客户端的 TTL 取 `min(lazy_cache_ttl, 原始 TTL)`，所以客户端看到的仍是上游原本那个短 TTL，不会被动拿到 24 小时有效期的旧地址。
- **`cache_negative` + `max_negative_ttl: 60`**：`NXDOMAIN`/`NODATA` 也缓存，但最多 60 秒。
- **刻意不配 `min_positive_ttl`**，见下方「坑 2」。

### `alidns_encrypted` / `dnspod_encrypted` — 四路上游

| 组 | 上游 | 组内并发 | `dial_addr` |
| --- | --- | --- | --- |
| alidns | `quic://dns.alidns.com:853`（DoQ）<br>`h3://dns.alidns.com/dns-query`（DoH3） | 2 | `223.5.5.5` / `223.6.6.6` |
| dnspod | `tls://dot.pub:853`（DoT）<br>`https://doh.pub/dns-query`（DoH） | 2 | `1.12.12.12` / `120.53.53.53` |

组内靠 `forward.concurrent: 2` 并发，组间靠 `fast_fallback.always_standby: true` 同时起跑，叠起来就是 4 路。

**每个上游都写了 `dial_addr`**，理由见「坑 3」。绑 IP 后 TLS 仍按 `addr` 里的主机名做 SNI 和证书校验，安全性不打折。

`response_selection: balanced` 管的是**同一组内**怎么挑：优先采纳带有效地址的完整答案；只有遇到 `NXDOMAIN`/`NODATA` 时才多等 100ms，防止单个上游误报把域名判死。

`enable_pipeline` 控制 DoT 是否走 RFC 7766 流水线复用。**这里设 `false`**，理由见「坑 4」。

**`SERVFAIL`/`REFUSED`/`FORMERR`/`NOTIMP` 才 drop 并换上游**；`NXDOMAIN` 和 `NOERROR/NODATA` 是有效结果，必须保留——否则一个真实不存在的域名会触发四路重复查询。

### `fast_fallback` — 并发与采纳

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

---

## 三个踩过的坑

### 坑 1 · TUN 会污染 TCP 探测，让 IP 优选彻底失效

**现象**：同时配 `tcp:443` / `tcp:80` / `ping` 时，`tcp:443` 平均 **1.20ms**（45,106 次，仅 2 次失败），`tcp:80` 平均 **1.07ms**，而 `ping` 平均 **174ms**。

**原因**：TUN 模式下发往公网 IP 的 SYN 被本机 Mihomo 内核接管、在本地就完成了握手，测到的是**本机回环延迟**。更糟的是 `update_best_score` 对同一个 IP 取各方法**最小值**——`min(1ms, 1ms, 174ms) = 1ms`，假数据把真数据整个覆盖，优选等于没做。

**而且绕不开**：`bind_to_device` / `so_mark` 这两个绕过手段在源码里是 `#[cfg(target_os = "linux")]`，**Windows 上根本不编译进来**。所以 Windows + TUN 环境下没有"用 TCP 绕过 TUN 测真实延迟"的办法。

**做法**：`probe_methods` 只留 `["ping"]`，`selection_mode` 改 `background`。

> **存疑**：`ping` 的 174ms 均值对国内 CDN 偏高，可能是 ICMP 也被 TUN 代理走了。只要客户端同样走这个代理，测量口径是一致的；如果局域网里有直连（不走代理）的客户端，优选结果对它们就不准。要确认的话，在一台直连的机器上手动 `ping` 同一批 CDN IP 对比。

### 坑 2 · `min_positive_ttl` 是"准入过滤器"，不是 TTL 下限

```rust
// src/plugin/executor/cache/mod.rs
if let Some(min) = self.config.min_positive_ttl && ttl < min {
    return CacheTtlDecision::Skip(CacheSkipReason::LowPositiveTtl);
}
```

它把 `TTL < min` 的记录**直接拒绝写入缓存**，而不是"把短 TTL 抬高到 min 秒"。

国内主流 CDN 上游 TTL 普遍 13~59 秒（百度 13~37s、腾讯 16~54s、B 站 57s）。配成 `60` 的结果是这些高频域名**一条都进不了缓存**，每次还得花 40~50ms 走上游，`lazy_cache_ttl` 也白配了——实测 `cache_skip_total{reason="low_positive_ttl"}` 直接涨到 36 并在继续涨。

**做法**：不配这个字段。真要抬高 TTL，另外挂 `ttl` 执行器插件。

### 坑 3 · 加密上游不写 `dial_addr`，连接池被反复推倒重建

**现象**：日志每隔几十秒刷一次

```text
Upstream IP address changed, refreshing connection pool server=dot.pub old_ip=1.12.12.12 new_ip=120.53.53.53
WARN DNS query failed: DNS protocol error: request canceled
```

`network_upstream_pool_refresh_total{reason="ip_changed"}` 累计 **1,681 次**（`dot` 778、`doh2` 737、`doq`/`doh3` 各 83），`dnspod_dot` 累计报错 568 次。

**原因**：`doh.pub` / `dot.pub` 的 A 记录在 `1.12.12.12` 和 `120.53.53.53` 之间轮询，TTL 只有 16~90 秒。后台 bootstrap 每解析出另一个 IP，整个连接池就被拆掉重建，正在复用的在途请求被强行掐断。

**做法**：每个上游显式绑 `dial_addr`。代价是 IP 真变了要手工更新，所以保留 `bootstrap_dns` 作兜底。

### 坑 4 · DoT 单连接流水线在 dot.pub 上不稳定，`enable_pipeline` 要关

**证据**（`oxidns probe upstream` 跑单连接 16 并发两轮）：

```text
tls://dot.pub:853  --dial-addr 1.12.12.12
  round #1 finished (16/16 ok)
  round #2 finished ( 0/16 ok)
  finished (serial=reachable, concurrency=unstable)

tls://dot.pub:853  --dial-addr 120.53.53.53
  round #1 finished (16/16 ok)
  round #2 finished ( 0/16 ok)
  finished (serial=reachable, concurrency=unstable)
```

两个 IP 都复现：单个直连查询没问题，但一条连接上叠并发时第二轮**全部失败**——典型的是服务端在第一波之后掐了连接或限流。

**影响**：`dnspod` 这条分支在 `always_standby` 下绝大多数查询会被 alidns 抢先、随即取消（实测 265 次里 231 次是 cancelled）。给一个“大多数时候被取消”的分支开启一个已经证实不稳的特性，只有下行风险没有收益。

**做法**：`enable_pipeline: false`。注意这个坑和 `dial_addr` **无关**——绑了 IP 之后依然复现，所以“固定 IP 就顺手把流水线也打开”是错的。

> 同一组内另一条 DoH（`doh.pub`）在高并发下也会退化（16 并发只 8 成功）。当前 `concurrent: 2` 下影响有限，但这说明这条上游的容量明显不如阿里。

---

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

调优前后对照（同一台机器）：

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

---

## 参考

- [本项目配置文件](./config.yaml)
- [配置总览](https://oxidns.org/configuration)
- [sequence 与控制流](https://oxidns.org/configuration/sequence)
- [上游转发与缓存](https://oxidns.org/plugin-reference/executor/resolution)
- [IP 优选与响应处理](https://oxidns.org/plugin-reference/executor/response)
- [运维与故障排查](https://oxidns.org/operations)
