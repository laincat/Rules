<p align="center">
  <img src="https://github.com/MetaCubeX/mihomo/blob/Alpha/Meta.png" width="150" />
</p>

<h1 align="center">Mihomo</h1>

<p align="center">mihomo（原 Clash Meta）规则集与自动更新日志。</p>

<p align="center">
  <a href="https://wiki.metacubex.one/">官方文档</a> ·
  <a href="Changelog/readme.md">更新日志</a>
</p>

---

## 目录

| 目录 | 内容 |
|---|---|
| [`Advertising/`](Advertising/) | 去广告规则集（2 个 `domain` 分片 `.mrs` + 4 个 `classical` 分片 `.yaml`） |
| [`Ruleset/`](Ruleset/) | 常规规则集（`Special` / `Ozon` / `AI` / `Comics`…） |
| [`Changelog/`](Changelog/readme.md) | **自动更新日志**：Alpha 提交的中文摘要 |

## 引用方式

> 仓库的 `config.yaml` 是 LAN 示例，不建议原样运行。它会在所有 IPv4 接口监听管理端口和 DNS，且控制接口口令默认没有启用。只在本机使用管理接口时，设置 `external-controller: 127.0.0.1:9090`；需要远程管理时，先设置强 `secret` 并限制防火墙来源。LAN DNS 和代理的监听范围按需独立配置。

本仓库提供的 Advertising.Reject、RejectExtra、AI 和 Ozon 域名主文件使用 `behavior: domain` 和 `format: mrs`。其他规则文件使用 `behavior: classical` 和 `format: yaml`。

[示例配置](config.yaml)还引用 SKK 的 `.txt` 文件。它们每行一条规则，没有 YAML 的 `payload` 键，须使用 `format: text`。其中 `domainset` 目录使用 `behavior: domain`，`non_ip` 和 `ip` 目录使用 `behavior: classical`。检查配置后还要确认每个 provider 的 `ruleCount` 大于零。

示例的阿里公共 DNS 使用 `quic://dns.alidns.com:853`。[阿里云](https://help.aliyun.com/zh/dns/httpdns-what-is-mobile-resolution-httpdns)支持 DoQ，[RFC 9250](https://www.rfc-editor.org/rfc/rfc9250.html#section-4.1.1)规定默认端口为 UDP 853。检查时可在隔离配置中单独测试 DoQ。两条 DoH 也能应答，整组查询成功无法证明每一条上游可用。

以下是 Special 的引用示例。

```yaml
rule-providers:
  special:
    type: http
    behavior: classical          # ← 必须是 classical
    url: "https://raw.githubusercontent.com/laincat/Rules/main/Mihomo/Ruleset/Special.yaml"
    path: ./ruleset/Special.yaml
    interval: 43200

rules:
  - RULE-SET,special,Proxy
  - MATCH,Proxy
```

> ⚠️ `behavior` 写成 `domain` 会导致规则**静默全部失效**且不报错。
> 格式定义以 [mihomo 官方文档](https://wiki.metacubex.one/)为准。

Ozon 与 AI 是自动生成的双文件规则集（.mrs 主 + .yaml 补充），
引用方式见 [`Ruleset/readme.md`](Ruleset/readme.md)。

## ⚠️ 目录改名说明（Clash → Mihomo）

本目录原名 **`Clash/`**，已改名为 **`Mihomo/`**。

**旧地址需要尽快改掉。** `raw.githubusercontent.com` 是路径直取、**没有重定向**,
所以此前订阅了 `.../main/Clash/...` 的配置要改地址：

```
旧：https://raw.githubusercontent.com/laincat/Rules/main/Clash/Ruleset/Special.yaml
新：https://raw.githubusercontent.com/laincat/Rules/main/Mihomo/Ruleset/Special.yaml
```

改名后旧路径曾短暂返回 CDN 缓存，2026-12-18 复查示例中的旧路径返回 404。请直接更新到 `Mihomo/` 路径。


## Docker / 本机部署边界

此配置按自用场景保留 LAN 代理、DNS 监听与 TUN/auto-route。LAN 可用不等于应该把端口暴露到公网：Docker 映射端口时绑定实际可信内网地址，并用宿主机防火墙限制来源；不要默认转发路由器公网端口。使用 host 网络时，容器内监听直接作用于宿主机。

控制 API 与 LAN 代理是不同入口。远程控制需要在部署侧私有配置中填入强 `secret`，不要提交到仓库；只在本机控制时，可在部署侧将 controller 绑定回环。Docker bridge 下需要从宿主机访问容器面板时，应显式规划容器监听和宿主机端口绑定，不能直接照抄回环地址。公共样例中的注释口令没有启用认证。本文不代替实际防火墙、端口和设备验证。
