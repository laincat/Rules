# Surge Telegram 每周更新日志（自动生成）

> 数据来源：[@SurgeTestFlightFeed](https://t.me/SurgeTestFlightFeed)。
> 本页只汇总最近 7 天的 Telegram 公告，并自动生成中文翻译。

## [#493](https://t.me/SurgeTestFlightFeed/493) · 2026-12-16

### 展望 Surge Mac 7.0

随着我们准备推出 Surge Mac 7.0 并进入假日季，我们将暂时停止发布测试版构建。

The Surge Mac 7.0 许可模式保持不变。一如既往，拥有有效更新订阅的用户将无需支付额外费用即可获取 7.0 升级。未来，我们还将加快发布节奏，更频繁地推出主要版本。

祝您节日快乐，敬请期待后续内容。

## [#492](https://t.me/SurgeTestFlightFeed/492) · 2026-12-15

由于 Apple 假期的审核安排，公告发布时，Surge iOS 6.1.0 仍在等待 App Store 审核。它会带来与 Surge Mac 6.13.0 相同的引擎更新。

## [#491](https://t.me/SurgeTestFlightFeed/491) · 2026-12-15

此版本还改进了在网络变更、Wi-Fi 漫游和系统休眠期间的连接韧性，同时降低了高负载网关部署中的内存消耗。

Surge Mac 6.13.0 在智能流量路由、网络可靠性、安全性和可观测性方面迈出了重要一步。

完整发布说明：[https://nssurge.com/support/mac/release-notes](https://nssurge.com/support/mac/release-notes)

## [#490](https://t.me/SurgeTestFlightFeed/490) · 2026-12-15

Surge Mac 6.13.0 现已正式发布。

隆重推出智能策略组 3.0、VIF 锁定功能、全新设计的 Web 仪表盘、增强的 TLS 功能，以及 Surge 引擎的全面重大改进。

### 智能策略组 3.0

智能策略组现在更智能、更快速、更可靠。

- 现在，在为每个站点选择最佳策略时，传输速度将与延迟一并被考虑。
- 策略组选择更稳定，不必要的切换更少，故障转移更快。
- 在包括 YouTube 在内的 Google 服务中统一策略组选择，以防止会话不一致。
- 基于 AS 的直接 IP 连接分组。
- 对于使用策略组作为其底层代理的代理，现在可自动重试。
- 全新的“智能决策”界面可让您深入了解策略选择、响应时间以及策略切换背后的原因。

所有现有的智能策略组都将自动升级。无需进行任何配置更改。

### VIF 锁定（Beta 版）

防止网络流量在增强模式意外中断（包括程序崩溃、软件更新或网络扩展失败期间）时绕过 Surge。

VIF Lockdown uses kernel-enforced reject routes that remain effective even when Surge is not running.

在“设置”→“常规”→“网络”中启用它。

### 高级 TLS 与密码学

- 为 Apple 和 Chromium 客户端提供原生 TLS 客户端指纹模拟功能。
- 为基于 TLS 和 QUIC 的代理提供加密客户端问候 (ECH) 支持，且无不安全回退。
- 用于 VLESS REALITY 的后量子 ML-DSA-65 服务器身份验证。
- 用于 SSH 代理的后量子混合密钥交换（ML-KEM-768 + X25519）。
- 扩展了 TLS 椭圆曲线兼容性。
- TrustTunnel 客户端随机前缀支持。

### Tailscale & WireGuard

- 为 Tailscale 提供可配置的 UDP 监听端口，以启用静态端口转发。
- MagicDNS 短名称支持。
- 可配置的端对端直通端口，并保留原始端对端 IP。
- 改进了 DNS 路由和 App Connector 兼容性。
- Faster TCP loss recovery and better upload performance on lossy and high-latency networks.
- 通过 Surge Keystore 在系统钥匙串中安全存储 WireGuard 私钥。
- 为已启用 keepalive 的符合条件的对等端执行主动 WireGuard 握手。

### 全新网页仪表盘

内置的 Web Dashboard 已完全重写，使用一个全面的基于网页的管理界面取代了 yasd。

直接从您的浏览器管理策略组、检查请求、监控流量、捕获 HTTP 流量、编辑规则集、管理 DNS、模块、脚本、配置文件、外部资源、设备和设置。

Also introduces a new real-time traffic speed API.

### 中间人攻击与脚本编写

- 支持导入 ECDSA MitM CA。
- 更快的中间人握手和更低的计算开销。
- 显著降低了 WebView 脚本的内存消耗。
- 改进了 JavaScriptCore 和 WebView 脚本引擎之间的一致性。
- 改进了脚本执行的稳定性、并发性和资源管理。
- 支持导出密钥库，并可将中间人攻击 CA 证书更轻松地迁移到系统钥匙串。

### 更强大的配置与管理能力

- PROCESS-NAME 规则现在可以匹配子进程和可归属的系统网络服务，并保留 `include-children`。
- 支持对规则进行直接文本编辑，并具备实时验证功能。
- 可编辑的配置文件部分，可跨多个本地 `#!include` 文件。
- 全新的策略组浏览器，即使面对数千条策略也能保持响应。
- 与已同步或共享的配置文件无关的每台设备专属诊断设置。
- 接管 IPv6 RA，无需 Surge 的 DHCP 服务器。
- 改进了外部资源管理、代理共享和 DNS 检查。

### 扩展语言支持

Surge Mac 和 Surge Dashboard 现已支持日语、韩语和俄语，同时改进了本地化功能和 VoiceOver 无障碍支持。

### 性能与可靠性

在 HTTP/2、HTTP/3、QUIC、XHTTP、VLESS、TrustTunnel、Ponte、Tailscale、WireGuard、加密 DNS、脚本编写和配置文件管理等方面进行了广泛的改进和修复。

## [#489](https://t.me/SurgeTestFlightFeed/489) · 2026-12-15

Surge 确认，iOS 27.3 正式版已修复此前导致网络扩展意外退出的这个问题。使用 iOS 27.3 RC 的用户仍需更新到正式版。

## [#488](https://t.me/SurgeTestFlightFeed/488) · 2026-12-12

### Beta 更新

#### Surge 引擎

- Surge 设备在 Tailscale 管理控制台中将不再显示“有可用更新”。Surge 现在会报告 Tailscale 1.106.5。当连接到 Tailscale 自己的协调服务器时，它还会采用服务器宣布的最新稳定版本，因此无需等待 Surge 更新，该指示器就会自动消失。其他协调服务器（例如 Headscale）则会保留内置版本。
- 现在，仅由 `#!include` 行组成、用于指定两个或多个本地文件的配置文件部分已可编辑。此前，在编辑此类 [Proxy Group] 中的策略组时，会因“分离的部分...位于只读文件或受管理的配置文件中”而失败。每个条目都会被写回其原始文件，而新条目则会添加到主配置文件中。此功能适用于 [Proxy]、[Proxy Group] 以及 [Rule] 和 [Host] 等基于行的部分。包含 URL、企业或受管理来源的部分，以及 [General] 等键值对部分，仍保持只读状态。
- 修复了当连接在握手后立刻变得不可用时（例如设备进入睡眠状态时），DNS-over-HTTP/3 和 DNS-over-QUIC 查询会一直挂起直到空闲超时的错误。现在这些查询会立即失败，下一次查询则会建立新连接。
- 修复了当一条规则将 WireGuard 或 Tailscale 对等体发送到此设备的 UDP 流量路由到此设备的 Ponte 设备策略组时，该流量被丢弃的问题。
- 修复了一个 WireGuard 策略组的问题：该策略组使用了 `underlying-proxy` 并包含多个对等体，当首次连接立即失败后（例如网络尚未就绪时），它仍会继续为其余对等体打开连接。

#### Surge Mac

- 如果在 Surge 运行时移动、删除或替换了 [Surge.app](http://Surge.app/)，Surge 现在会提示您从新位置重新启动它，或在应用被移除时退出它。此前，规则编辑器可能会崩溃。通过此提示退出后，VIF Lockdown 将被释放，系统网络设置将如常恢复。
- 修复了 Surge 在 macOS 12 和 13 系统上，一旦在 WebView 引擎上运行脚本就会崩溃的问题。
- 修复了 Surge 在关闭时可能发生的崩溃问题。

#### Surge iOS

- 现在，Smart Decisions 功能已适用于作为其他组（例如选定组）成员的 Smart 组：在“策略组”列表中轻触并按住该组即可。
- 修复了在使用“选择颜色”功能自定义卡片颜色时，若通过滑动关闭颜色选择器，所选颜色会丢失的问题。现在，颜色一经选定便会立即应用，卡片预览也会在选择过程中实时更新。
- 修复了在 iOS 27 上，当系统显示的窗口小于其内容时，“最近请求”画中画窗口会截断其首行和末行的问题。

---

## 中文翻译

新增内容由 **Index-Translate** 自动翻译，缓存于 [`translations.json`](translations.json)。

代码、版本号和链接会先换为占位符；配置键、命令名等标识符由提示规则要求原样保留。译文通过格式与占位符校验后才使用。

当前窗口内没有待译条目。
