# OxiDNS 的四个排障案例

[配置说明](../../OxiDNS/README.md) · [插件](plugins.md) · [排障](troubleshooting.md) · [验收](checks.md)


## 坑 1 · TUN 会污染 TCP 探测，让 IP 优选彻底失效

**现象**：同时配 `tcp:443` / `tcp:80` / `ping` 时，`tcp:443` 平均 **1.20ms**（45,106 次，仅 2 次失败），`tcp:80` 平均 **1.07ms**，而 `ping` 平均 **174ms**。

**原因**：TUN 模式下发往公网 IP 的 SYN 被本机 Mihomo 内核接管、在本地就完成了握手，测到的是**本机回环延迟**。更糟的是 `update_best_score` 对同一个 IP 取各方法**最小值**——`min(1ms, 1ms, 174ms) = 1ms`，假数据把真数据整个覆盖，优选等于没做。

**而且绕不开**：`bind_to_device` / `so_mark` 这两个绕过手段在源码里是 `#[cfg(target_os = "linux")]`，**Windows 上根本不编译进来**。所以 Windows + TUN 环境下没有"用 TCP 绕过 TUN 测真实延迟"的办法。

**做法**：`probe_methods` 只留 `["ping"]`，`selection_mode` 改 `background`。

> **存疑**：`ping` 的 174ms 均值对国内 CDN 偏高，可能是 ICMP 也被 TUN 代理走了。只要客户端同样走这个代理，测量口径是一致的；如果局域网里有直连（不走代理）的客户端，优选结果对它们就不准。要确认的话，在一台直连的机器上手动 `ping` 同一批 CDN IP 对比。

## 坑 2 · `min_positive_ttl` 是"准入过滤器"，不是 TTL 下限

```rust
// src/plugin/executor/cache/mod.rs
if let Some(min) = self.config.min_positive_ttl && ttl < min {
    return CacheTtlDecision::Skip(CacheSkipReason::LowPositiveTtl);
}
```

它把 `TTL < min` 的记录**直接拒绝写入缓存**，而不是"把短 TTL 抬高到 min 秒"。

国内主流 CDN 上游 TTL 普遍 13~59 秒（百度 13~37s、腾讯 16~54s、B 站 57s）。配成 `60` 的结果是这些高频域名**一条都进不了缓存**，每次还得花 40~50ms 走上游，`lazy_cache_ttl` 也白配了——实测 `cache_skip_total{reason="low_positive_ttl"}` 直接涨到 36 并在继续涨。

**做法**：不配这个字段。真要抬高 TTL，另外挂 `ttl` 执行器插件。

## 坑 3 · 加密上游不写 `dial_addr`，连接池被反复推倒重建

**现象**：日志每隔几十秒刷一次

```text
Upstream IP address changed, refreshing connection pool server=dot.pub old_ip=1.12.12.12 new_ip=120.53.53.53
WARN DNS query failed: DNS protocol error: request canceled
```

`network_upstream_pool_refresh_total{reason="ip_changed"}` 累计 **1,681 次**（`dot` 778、`doh2` 737、`doq`/`doh3` 各 83），`dnspod_dot` 累计报错 568 次。

**原因**：`doh.pub` / `dot.pub` 的 A 记录在 `1.12.12.12` 和 `120.53.53.53` 之间轮询，TTL 只有 16~90 秒。后台 bootstrap 每解析出另一个 IP，整个连接池就被拆掉重建，正在复用的在途请求被强行掐断。

**做法**：每个上游显式绑 `dial_addr`。代价是 IP 真变了要手工更新，所以保留 `bootstrap_dns` 作兜底。

## 坑 4 · DoT 单连接流水线在 dot.pub 上不稳定，`enable_pipeline` 要关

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
