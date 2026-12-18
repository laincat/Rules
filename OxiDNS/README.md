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
      │    ├─ primary_path    DoQ ┐ concurrent: 2
      │    │                 DoH3┘
      │    └─ secondary_path    DoT ┐ concurrent: 2
      │                      DoH ┘
      └─ 有响应 → accept ／ 无响应 → reject SERVFAIL
```

**任一时刻最多 4 条上游查询在飞**，两组同时查询，前 100 ms 优先采纳阿里 DNS。管理面板 `TCP :9199`（HTTP Basic Auth）。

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

对支持热重载的字段，修改后可在本机重载。其他字段见[常见问题](../docs/oxidns/checks.md#常见问题)。

```powershell
curl.exe -u admin:<password> -X POST http://127.0.0.1:9199/api/reload
```

## 插件逐个说明

[查询记录、IP 优选、缓存和两组并发上游](../docs/oxidns/plugins.md)

<a id="三个踩过的坑"></a>

## 排障案例

[四个排障案例，包括 DoT 流水线与连接池](../docs/oxidns/troubleshooting.md)

## 验收

[校验命令、指标和历史实测](../docs/oxidns/checks.md)

## 常见问题

[监听、重载、缓存与平台限制](../docs/oxidns/checks.md)

## 参考

- [本项目配置文件](./config.yaml)
- [配置总览](https://oxidns.org/configuration)
- [sequence 与控制流](https://oxidns.org/configuration/sequence)
- [上游转发与缓存](https://oxidns.org/plugin-reference/executor/resolution)
- [IP 优选与响应处理](https://oxidns.org/plugin-reference/executor/response)
- [运维与故障排查](https://oxidns.org/operations)
