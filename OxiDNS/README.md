# OxiDNS 自用旁路由 DNS 配置

一套跑在 Windows 上的 [OxiDNS](https://github.com/svenshi/oxidns) 配置：局域网 DNS 同时向四路加密上游（DoQ / DoH3 / DoT / DoH）并发查询、先到先采纳，响应 IP 测速优选，缓存激进但可控。配置文件见 [`config.yaml`](./config.yaml)。

> 本仓库放的是**某台机器当前在跑的那一份**，不是 OxiDNS 的通用模板。OxiDNS 用插件和 `sequence` 组合策略，升级后新增的插件、参数语义变化、bundle 差异都要先对照当前安装版本的文档再改。
>
> 编写依据：OxiDNS **1.7.1 (full)**。较早或较新的版本请先跑一次 `oxidns check` 再上线。

---

## 1. 数据流

```text
客户端 UDP/TCP :5335
        │
        ▼
      main
        │
        ├─ query_recorder     落 SQLite，供 WebUI 查串
        ├─ ip_select          回程整形：对 A/AAAA 测速、裁剪
        ├─ dns_cache          收完整 RRset（命中则直接返回）
        ├─ fast_fallback      两条分支同时起跑（always_standby）
        │    ├─ primary_path    alidns：DoQ + DoH3，concurrent: 2
        │    └─ secondary_path  dnspod：DoT + DoH，concurrent: 2
        └─ !has_resp → reject SERVFAIL，否则 accept

同时在飞的上游查询：4 条，先返回可采纳答案者胜、其余立即取消
管理面板/API：TCP :9199（HTTP Basic Auth）
```

> `primary_path` / `secondary_path` 这两个 tag 名是早期主备模型留下的历史命名。`always_standby: true` 下两者同时起跑，**不构成主备关系**，改配置时别被名字误导。

关键点：`ip_select` 排在 `dns_cache` **之前**。`ip_selector` 实现 `with_next`，属于"回程处理器"——它先放行下游把完整响应灌进缓存，再在返回路上裁剪。所以缓存里存的是上游原样的完整 RRset，不是被砍到只剩 1 个 IP 的版本；否则缓存会让所有客户端永远只拿到测速那一刻的最优节点。

---

## 2. 快速开始

1. **改口令**。把 `api.http.auth.password` 换成自己的强密码（或写密文），不要用仓库里的 `xxx`。
2. **处理 TUN**。如果 OxiDNS 跑在 Sparkle / Mihomo 的 TUN 后面，必须在 Sparkle 侧把引导 DNS 地址排除出 TUN（见 §4.2）；`config.yaml` 本身做不到这件事。
3. **本地校验**，不要跳过：

   ```powershell
   .\oxidns.exe check -c .\config.yaml -d .
   ```

4. **启动**，然后分别确认：WebUI / API、UDP 与 TCP 的 DNS、本机及局域网客户端。
5. **改动后热重载**而不是重启：

   ```powershell
   curl.exe -u admin:<password> -X POST http://127.0.0.1:9199/api/reload
   ```

   热重载通常 100~200ms 完成，进程不中断，在途连接不清空。只有 `[cache]`、`[telemetry]`、`[node]` 这类段才需要重启。

---

## 3. 参数逐项说明

### 3.1 监听与凭据

- `dns_udp` / `dns_tcp` 监听 `0.0.0.0:5335`，接收局域网 IPv4 的 UDP/TCP 查询。
  用 5335 而非 53：非特权端口，不需要管理员权限或端口转发；代价是客户端或路由器必须显式填端口。客户端若不能自定义 DNS 端口，就得在本机做一层转发，或者由路由器接管 53 再转上游。
- WebUI/API 监听 `0.0.0.0:9199`，HTTP Basic Auth。
- `0.0.0.0` 会绑到所有 IPv4 网卡。**必须**用 Windows 防火墙或上游防火墙限制 9199 和 5335 的访问来源，只放可信局域网。

### 3.2 引导 DNS（`network.outbound`）

`bootstrap_dns` 只负责解析 `dns.alidns.com`、`dot.pub`、`doh.pub` 这些**上游的主机名**，不处理客户端查询。它的 `proxy: none` 表示 OxiDNS 不为这些连接配置代理。

> `proxy: none` **不会**自动修改 Windows 路由，也**不能**保证流量绕开 Mihomo TUN。OxiDNS 跑在 Sparkle/Mihomo TUN 后面时，必须在 Sparkle 的 `tun.route-exclude-address` 里排除实际使用的引导 DNS 和必要的上游 IP，并自行确认排除项已生效。IP 可能变化，按当前解析结果和路由状态维护。配置文件里提一句 Windows 主机路由只是给日后排错留线索，本 YAML 不会创建或删除任何系统路由。

### 3.3 四路加密上游

| 组 | 上游 | 组内并发 |
| --- | --- | --- |
| alidns | `quic://dns.alidns.com:853`（DoQ）、`h3://dns.alidns.com/dns-query`（DoH over HTTP/3） | `concurrent: 2`，两条同时打 |
| dnspod | `tls://dot.pub:853`（DoT）、`https://doh.pub/dns-query`（DoH） | `concurrent: 2`，两条同时打 |

组内靠 `forward` 的 `concurrent: 2` 并发，组间靠 `fast_fallback` 的 `always_standby: true` 同时起跑，所以**任一时刻最多 4 条上游查询同时在飞**。`response_selection: balanced` 只决定同一组的并发响应怎么挑：优先采纳带有效地址的完整答案，只有遇到 `NXDOMAIN`/`NODATA` 时才多等 100ms，防止单个上游误报把整个域名判死。

**每个上游都显式写了 `dial_addr`**，这是本配置里最容易被忽略、但收益最大的一条，原因见 §4.3。

`enable_pipeline: true` 让 DoT 走 RFC 7766 流水线复用。早期曾经因为它探测不稳而关掉；固定 `dial_addr` 之后实测错误归零，所以重新打开。如果后续在低带宽或异常链路上重新出现流水线相关错误，把它改回 `false` 是安全回退。

两个组都把 `SERVFAIL` / `REFUSED` / `FORMERR` / `NOTIMP` 视为可清除并重试的响应；正常的 `NXDOMAIN` 和 `NOERROR/NODATA` 作为有效 DNS 结果保留，不会被当成故障去换上游——这条很重要，否则一个真实不存在的域名会触发四路重复查询。

### 3.4 四路并发与快速采纳（`fast_fallback`）

```yaml
threshold: 100        # 偏向 alidns 的采纳窗口，不是「备用何时启用」
always_standby: true  # 两条分支同时起跑，不等阈值
```

`always_standby: true` 下**没有主备之分**：alidns 组和 dnspod 组在 t=0 同时发起，各自再并发两条，四路查询同时在飞。任何一路返回可采纳的答案，其余在途分支立即中止。

`threshold` 在这里的语义要特别小心——它不是「备用通道的启用延迟」，而是**一个偏向 alidns 的采纳窗口**：若 dnspod 在 100ms 内先返回，答案先暂存、不立即采纳；这 100ms 内 alidns 回来就用 alidns，超过 100ms 才启用暂存的 dnspod 结果。国内加密 DNS 正常响应普遍 < 40ms，所以这个窗口绝大多数时候根本不会被触发。

> 想要完全对等的四路竞速（谁的答案先到就用谁），把 `threshold` 设为 `0`。OxiDNS 支持该取值且有对应测试覆盖。代价是两个组存在 1~2ms 级抖动差时，采纳结果会在它们之间来回跳。

`always_standby: true` 的代价是上游请求量约为单路查询的 4 倍；收益是任一上游抖动或单点故障都不影响响应。实测四路 `error_total` / `timeout_total` 均为 0。

### 3.5 IP 测速优选（`ip_select`）

```yaml
selection_mode: background
probe_methods: ["ping"]
probe_stagger: 50
probe_timeout: 350
max_wait: 400
top_n: 1
dnssec_policy: reorder_only
max_parallel_probes: 64
cache: { enabled: true, size: 8192, ttl: 1800, failure_ttl: 60 }
```

- **`background`**：冷查询不等待测速，直接把上游的完整 A/AAAA 集合返回给客户端，测速在后台跑并写入探测缓存；下一次命中缓存时才按测到的延迟收敛成 `top_n` 个。这是"首包快"和"后续准"的折中。
  `best_within_budget` 则是每次冷查询都阻塞到测速出结果（上限 `max_wait`），实测把单次 DNS 拖到 200~400ms；除非你只在意"每次都给最优 IP"而不在意延迟，否则不要用。
- **`probe_methods: ["ping"]`**：只用 ICMP。**不要加 `tcp:443` / `tcp:80`**，原因见 §4.1。
- **`probe_stagger` / `probe_timeout` / `max_wait`**：多方法错峰间隔、单次探测超时、单次查询等待测速的总预算。国内 CDN 节点超过 350ms 基本没有优选价值，把超时压短可以避免个别异常节点拖死尾延迟。
- **`top_n: 1`**：只留一个地址。要给客户端留一点切换余地就调大。
- **`dnssec_policy: reorder_only`**：有 DNSSEC 记录时只调整顺序、不删地址，避免破坏签名覆盖范围。
- **`cache.ttl: 1800`**：探测结果缓存 30 分钟。太短会导致反复拉起探测（Windows 下 ping 是起子进程，开销不低），太长会让 CDN 节点变更后优选滞后。

### 3.6 缓存（`dns_cache`）

```yaml
size: 16384
lazy_cache_ttl: 86400
short_circuit: true
cache_negative: true
max_negative_ttl: 60
```

- **`lazy_cache_ttl: 86400`**：乐观缓存（serve-stale）。条目过了原始 TTL 不立刻丢弃，而是继续保留并在后台异步刷新。过期条目被命中时，返回给客户端的 TTL 是 `min(lazy_cache_ttl, 原始 TTL)`，也就是**客户端看到的仍然是上游原来的短 TTL**，不会被动拿到一个 24 小时有效期的旧地址。
- **`short_circuit: true`**：命中即直接结束执行链，不再往下游走。这也是 `ip_select` 必须排在 cache 前面的原因之一。
- **`cache_negative` + `max_negative_ttl: 60`**：`NXDOMAIN` / `NODATA` 也缓存，但最多 60 秒，平衡"少打上游"和"域名刚注册就能通"。
- **没有配 `min_positive_ttl`**。这不是遗漏，是刻意不配，原因见 §4.2。

---

## 4. 三个踩过的坑（改配置前务必先读）

这三条都来自本机实测，不是理论推测。

### 4.1 Mihomo/Sparkle TUN 会污染 TCP 探测，让 IP 优选彻底失效

**现象**：`ip_selector` 同时配了 `tcp:443`、`tcp:80`、`ping`，指标里 `tcp:443` 平均耗时 **1.20ms**（45,106 次，仅 2 次失败），`tcp:80` 平均 **1.07ms**，而 `ping` 平均 **174ms**。

**原因**：TUN 模式下，OxiDNS 发往公网 IP 的 SYN 直接被本机 Mihomo 内核接管并在本地完成握手，测到的是**本机回环延迟**，不是远端服务器的延迟。更糟的是 `update_best_score` 对同一个 IP 取各探测方法的**最小值**——`min(1ms, 1ms, 174ms) = 1ms`，假的 TCP 结果把真实的 ping 结果整个覆盖掉，优选等于没做。

**同时付出的代价**：`probe_stagger: 100` + 3 个方法意味着每次冷查询都要多等 `100ms`（等 tcp:80）和 `200ms`（等 ping 被拉起）才能出结果，而且真的去起了三万多次 `ping.exe` 子进程。

**做法**：`probe_methods` 只留 `["ping"]`，`selection_mode` 改 `background`。

### 4.2 `min_positive_ttl` 是"准入过滤器"，不是 TTL 下限

源码里这个字段的语义是：

```rust
// src/plugin/executor/cache/mod.rs
if let Some(min) = self.config.min_positive_ttl && ttl < min {
    return CacheTtlDecision::Skip(CacheSkipReason::LowPositiveTtl);
}
```

它是**正响应的准入阈值**——`TTL < min` 的记录被直接拒绝写入缓存，而不是"把短 TTL 抬高到 min 秒"。

国内主流 CDN 上游 TTL 普遍落在 13~59 秒（百度 13~37s、腾讯 16~54s、B 站 57s / AAAA 80s）。配成 `min_positive_ttl: 60` 的结果是这些高频域名**一条都进不了缓存**，每次还要花 40~50ms 走上游，`lazy_cache_ttl` 也完全没有用武之地——实测指标直接给出 `cache_skip_total{reason="low_positive_ttl"} = 36` 并且在涨。

**做法**：不配这个字段。真需要抬高 TTL，应该另外挂 `ttl` 执行器插件，而不是用这个字段。

### 4.3 加密上游不写 `dial_addr`，连接池会被反复推倒重建

**现象**：日志每隔几十秒刷一次

```text
Upstream IP address changed, refreshing connection pool server=dot.pub old_ip=1.12.12.12 new_ip=120.53.53.53
WARN DNS query failed: DNS protocol error: request canceled
```

指标里 `network_upstream_pool_refresh_total{reason="ip_changed"}`：`dot` **778 次**、`doh2` **737 次**、`doq`/`doh3` 各 **83 次**，累计 **1,681 次**重建，同时 `dnspod_dot` 累计报错 568 次。

**原因**：`doh.pub` / `dot.pub` 的 A 记录在 `1.12.12.12` 和 `120.53.53.53` 之间轮询，TTL 只有 16~90 秒。后台 bootstrap 每解析出另一个 IP，OxiDNS 就把整个连接池拆掉重建，正在复用的在途请求被强行掐断。

**做法**：给每个上游显式绑定 `dial_addr`。

| 上游 | `dial_addr` |
| --- | --- |
| `dns.alidns.com` | `223.5.5.5` / `223.6.6.6` |
| `doh.pub` / `dot.pub` | `1.12.12.12` / `120.53.53.53` |

绑 IP 之后 TLS 证书仍然按 `addr` 里的主机名校验（SNI 用主机名、连接用固定 IP），安全性和走 bootstrap 一致。代价是 IP 万一真的变了需要手工更新——所以建议同时保留 `bootstrap_dns` 作为兜底，并在网络变更后复查一次。

---

## 5. 实测基线

调优前后在同一台机器上的对比，供日后回归时对照。改动之后如果指标明显劣于此，说明有东西退回去了。

| 指标 | 调优前 | 调优后 |
| --- | --- | --- |
| 平均单次 DNS 处理耗时 | **179.7 ms** | — |
| 冷查询首包 | — | 40~98 ms（零测速等待） |
| 二次查询（命中缓存 + `top_n: 1`） | — | **0.35~0.42 ms** |
| `dns_cache` 命中率 | **10.2%**（13,417 / 131,517） | 短 TTL 域名全部命中 |
| `cache_skip_total{low_positive_ttl}` | 36（持续增长） | **0** |
| `tcp:443` / `tcp:80` 探测 | 45,106 / 44,796 次（全假） | 0 |
| 上游连接池重建（`ip_changed`） | 1,681 次 | 热重载后不再增长 |
| 上游 `error_total` / `timeout_total` | `dnspod_dot` 报错 568 | **0 / 0** |

验收命令：

```powershell
# 语法与插件依赖
.\oxidns.exe check -c .\config.yaml -d .

# 双栈解析（两轮：第一轮冷、第二轮应 <1ms）
Resolve-DnsName www.bilibili.com -Server 127.0.0.1 -DnsOnly
Resolve-DnsName www.bilibili.com -Server 127.0.0.1 -Type AAAA -DnsOnly

# 指标
curl.exe -u admin:<password> http://127.0.0.1:9199/api/metrics
```

看这几个计数：`cache_hit_total{kind="fresh"}`、`cache_hit_total{kind="stale"}`、`cache_skip_total`、`ip_selector_probe_total`、`ip_selector_selected_total`、`network_upstream_pool_refresh_total`、`forward_upstream_error_total`。

> `nslookup.exe` 在非 53 端口下受 TUN 影响可能报 `recvfrom: No error`，别据此判定 DNS 不通——用 `Resolve-DnsName` 或直接看 `/api/metrics` 和 `query_recorder` 里的记录。

---

## 6. 可扩展方向

按需加插件，并把对应规则接进 `main`。只加插件定义、不放调用，是常见的"配了但没生效"。

| 方向 | 做法 | 适用场景 |
| --- | --- | --- |
| 按域名分流 | `domain_set` / `qname` matcher + 多个 `forward` / `sequence` | 内网、国内、海外、特定服务走不同上游 |
| 按客户端分流 | `client_ip` matcher | 家庭设备、访客网络、儿童设备需要不同策略 |
| 广告与恶意域名过滤 | `adguard_rule` provider，或 `black_hole` 返回 `NXDOMAIN`/`NODATA` | 想在 DNS 层做拦截；当前配置未启用 |
| 本地域名与静态记录 | `hosts` 或 `arbitrary` | 内网 NAS、路由器、开发服务 |
| 缓存策略 | 调 `lazy_cache_ttl`、正/负 TTL 上限和缓存容量 | 想在上游短时不可用时更抗打 |
| 双栈与响应处理 | IPv4/IPv6 偏好、TTL 调整、响应重定向等执行器 | IPv6 不稳定、统一 TTL、兼容特定域名 |
| 加密 DNS 服务端 | 加 DoH / DoT / DoQ `server` 监听，配证书和密钥 | 希望客户端到 DNS 服务之间也加密 |
| 日志与指标 | `query_recorder`、`query_summary` 或接 Prometheus | 需要审计、追踪错误和延迟 |
| 网络联动 | 调 webhook / 脚本，或同步到 ipset/nftset/RouterOS | 自动更新防火墙或路由表 |

最后一个是**平台相关的**：`ipset`/`nftset` 只在 Linux 可用，`ros_address_list`/`ros_route` 需要 RouterOS 环境。别把 Linux/RouterOS 的示例直接套到 Windows。

---

## 7. 隐患与验证

1. 把 `api.http.auth.password` 换成唯一、够长的密码，确保它仓库里只保留脱敏占位值。
2. 配好 Sparkle/Mihomo TUN 排除项与 Windows 防火墙规则——这两块不由 `config.yaml` 创建。
3. 在 OxiDNS 实际工作目录运行配置校验：

   ```powershell
   .\oxidns.exe check -c .\config.yaml -d .
   ```

4. 启动后分别确认 WebUI/API、UDP 和 TCP 的 DNS、本机与局域网客户端，并观察 `cache_hit_total`、`ip_selector_probe_total`、`forward_upstream_success_total` 等指标。
5. 链路变化或升级后重新验证四路并发与采纳。仅 `/api/readyz` 成功不能证明所有外部上游都可用。

---

## 8. 参考

- [本项目配置文件](./config.yaml)
- [OxiDNS 配置总览](https://oxidns.org/configuration)
- [OxiDNS sequence 与控制流](https://oxidns.org/configuration/sequence)
- [上游转发与缓存](https://oxidns.org/plugin-reference/executor/resolution)
- [IP 优选与响应处理](https://oxidns.org/plugin-reference/executor/response)
- [运维与故障排查](https://oxidns.org/operations)
