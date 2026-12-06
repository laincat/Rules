# Surge Telegram 每周更新日志（自动生成）

> 数据来源：[@SurgeTestFlightFeed](https://t.me/SurgeTestFlightFeed)。
> 本页只汇总最近 7 天的 Telegram 公告，并自动生成中文翻译。

## [#479](https://t.me/SurgeTestFlightFeed/479) · 2026-12-04

### Beta 更新

#### Surge 引擎

- 现在，使用 REALITY 的 VLESS 代理可以通过新的 `reality-mldsa65-verify` 参数验证服务器的 ML-DSA-65 握手签名。设置该参数后，如果服务器未提供签名，或签名验证失败，连接将失败。分享链接将 `pqv` 映射到它，而 Mac 和 iOS 代理编辑器则将其作为 ML-DSA-65 公钥提供。
- TLS 现在默认也提供 P-384 和 P-521 密钥交换策略组，与 Chromium 和 Apple 保持一致。这解决了当网站仅接受这两种曲线中的一种时，即使应用本身可以直接连接，中间人攻击仍会因握手错误而失败的问题。TLS 1.3 连接保持不变。
- 现在，在策略或 [General] 中设置的 `test-timeout` 也会延长 Hysteria 2 及其他基于 QUIC 的代理的 QUIC 握手超时时间，以便它们在服务器响应延迟的有损网络上建立连接。此前，握手总是在 3 秒后放弃。如果没有显式的 `test-timeout`，超时时间仍保持为 3 秒。
- 在系统睡眠期间保持空闲的 MTProto 代理连接，现在会在唤醒后重置，因此 Telegram 会立即重新连接，而不会再等待上游连接已消失的链路。
- 修复了 Surge 运行一段时间后，DNS-over-HTTP/3 服务器停止响应的错误。当累积的查找请求达到一定数量后，所有后续的查询都会挂起。
- 修复了 XHTTP over HTTP/3 有时丢失响应末尾的问题。此外，还修复了在服务器拒绝过期的 0-RTT 票据后，所有 VLESS 加密连接均因“读取流 EOF”而失败的问题。Surge 现在会丢弃该票据并重新连接。
- 修复了在发送数据期间连接中断时，HTTP/2 连接（例如 TrustTunnel 和 HTTP/2 CONNECT 代理）发生崩溃的问题。
- 修复了一个无法加载的规则集，该规则集在每次请求时都会触发警告。由于仍有数百个规则集尚未下载，这会导致 Surge Mac 冻结超过一分钟，消耗数 GB 内存，并且资源下载进度始终无法推进。现在，每个规则集仅会报告一次此失败。
- 修复了当客户端将某个主机设置为 IP 地址时，Vector 服务器会丢弃发送到该客户端默认 UDP 主机的 UDP 数据包的问题。
- 现在，通过 DIRECT 的纯别名（例如 `On = direct`）传输的流量，在流量统计（如 iOS 主屏幕用量卡片）中将被计为 DIRECT 流量。此前，此类流量被计为代理流量。请求列表仍会显示别名名称。

#### Surge Mac

- “为当前网页添加规则”菜单项现在会出现在任何能够向 AppleScript 报告其当前标签页 URL 的浏览器中，例如 Yab。对于无法提供 URL 的应用（例如 DB Browser for SQLite），该菜单项将不再显示。检查浏览器时绝不会请求自动化权限。此外，还修复了 Safari Technology Preview 无法提供其 URL 的问题。
- 修复了当“检查更新”发现 Surge 已是最新版本时，更新窗口中仍会显示空白版本说明区域的问题。

#### Surge iOS

- Tailscale 对等节点现在会显示状态圆点：可访问时为绿色，通过 DERP 连接时为橙色，离线时为灰色。尚未建立隧道的在线对等节点现在显示“在线”，而非“未使用”。
- 在“主页”屏幕上，当 Surge 处于停止状态时显示的“Explore Surge”和“Surge on Other Devices”卡片现在新增了“隐藏”选项。这些卡片打开的内容也可以在“更多”中找到。
- “最近请求”中的筛选器现在可以重新排序：长按某个筛选器，然后沿条带拖动即可。新的顺序将被保存。
- 修复了 Surge 在某个网络上暂停后（例如从蜂窝网络加入一个已暂停的 Wi-Fi 网络时），外部控制器、HTTP API 和 Wi-Fi 接入仍停留在过期的 Wi-Fi 地址上，或完全没有任何地址的问题。
- 修复了应用有时在启动或切回前台时出现卡顿的问题。

## [#478](https://t.me/SurgeTestFlightFeed/478) · 2026-12-03

已知问题：Surge 在 iOS 27.3 Beta 1 上可能会意外停止 在 iOS 27.3 beta 1 上，系统“网络扩展”框架中的一个问题是 Surge 意外停止。该问题出在 iOS 本身，我们正在等待 Apple 在将来的更新中修复此问题。…

## [#476](https://t.me/SurgeTestFlightFeed/476) · 2026-12-01

### Beta 更新

#### Surge 引擎

- 修复了 DNS-over-HTTP/3 服务器在 Surge 运行一段时间后停止响应的问题：一旦累积了足够多的查找请求，后续的所有查询都会挂起。
- 修复了 XHTTP over HTTP/3 有时会在响应末尾丢失数据的问题。同时修复了当服务器拒绝过期的 0-RTT 票据后，所有 VLESS 加密连接均因“读取流 EOF”而失败的问题。Surge 现在会丢弃该票据并重新连接。
- TLS 现在默认也提供 P-384 和 P-521 密钥交换策略组，与 Chromium 和 Apple 保持一致。这修复了当网站仅接受这两种曲线中的一种时，TLS 中间人连接因握手错误而失败的问题，即使该应用可以直接连接到这些网站。TLS 1.3 连接保持不变。
- 修复了在发送数据期间连接中断时，HTTP/2 连接（例如 TrustTunnel 和 HTTP/2 CONNECT 代理）发生崩溃的问题。
- 现在，通过 DIRECT 的纯别名（例如 `On = direct`）传输的流量，在流量统计（如 iOS 主屏幕用量卡片）中将被计为 DIRECT 流量。此前，此类流量被计为代理流量。请求列表仍会显示别名名称。

#### Surge iOS

- 修复了应用有时在启动或切回前台时出现卡顿的问题。

## [#475](https://t.me/SurgeTestFlightFeed/475) · 2026-11-30

- 规则表现在新增了一个“字段/文本”切换开关，可用于编辑规则在配置文件中的原始写法，并在保存前显示解析错误。对于没有字段编辑器的规则（例如 SCRIPT、SRC-PORT 和 MAC-ADDRESS），以及策略不在策略菜单中的规则（例如 REJECT-DROP），现在会以文本形式打开，而不再是忽略双击或替换策略。
- 修复了在规则表中编辑已禁用的逻辑规则或规则集时导致其重新启用的问题。
- 修复了规则表中的选项被按钮栏截断的问题。现在该表会根据内容调整大小。
- 网关模式：IPv6 RA 接管不再需要 Surge 的 DHCP 服务器。在没有 DHCP 的情况下，选择“通过 RA 接管 IPv6”的设备，并手动设置其 IPv4 路由器。接管所有设备仍需 DHCP。
- Fixed turning off IPv6 RA Override leaving Surge as the IPv6 default router and DNS server of taken-over devices until Surge restarted. Those devices are now told to stop using it right away.
- 修复了 Steam 和 WeGame 等仅请求 IPv4 地址的应用程序，在已被 IPv6 RA 接管的双栈设备上无法获取地址的问题。现在，即使 Surge 的 DNS 服务器接收到的 IPv4 地址查询来自 IPv6，它也会使用一个虚拟 IP 进行响应。
- 现在，其端点已设置 `keepalive` 的 WireGuard 策略组会在配置文件加载时立即连接，因此其首次请求不再等待握手。当该策略组经过底层代理或与其他 WireGuard 部分共享其私钥时，此行为不适用；此外，无法访问的端点不会在后台重试。
- 空闲的出站 TCP 连接（例如 SSH 会话和长轮询）在短暂失去网络连接（例如在 Wi-Fi 漫游期间或从睡眠状态唤醒后）数秒后，将不再断开。如果服务器宕机，仍会在大约两分钟后被检测到。
- “将 MitM CA 移至钥匙串”操作可将存储在配置文件中的 CA 移至钥匙串项目。
- 修复了在将 CA 安装到系统后，直到 Surge 重启前，MitM 页面一直显示 CA 不受信任的问题。
- 修复了从 MitM 页面打开的 keystore 工作表中的按钮无法正常工作的问题。
- 现在，生成 CA 失败或无法将 keystore 项目添加到 keychain 的情况均会被报告。
- 当更新窗口中的发布说明无法加载时，现在窗口将显示错误信息和一个“重试”链接，而不是空白区域。

### Surge iOS

- 电池诊断：在“更多 > 诊断”中新增了一个开关，用于记录 Surge 在后台执行的操作。该开关默认处于关闭状态，7 天后会自动关闭。新的“电池使用情况”页面对此进行了说明：Surge 的 CPU 能耗、设备的待机数据、唤醒设备的原因以及 Surge 的后台任务。脚本会按其类型（计划触发、流量触发或其他触发）列出，并显示其运行次数、总运行时间和超时情况。
- 现在，应用程序、小组件以及 Surge tvOS 中相同功能（包括外部资源、脚本、Rewrite、MitM、Kill、Replay、Add Rule 和 Latency Benchmark）的图标均已统一。
- 修复了当 iCloud Drive 处于开启状态，且 Surge 是从 VPN 设置或“按需”启动，或是在 iCloud Drive 开启时已在运行的情况下，MCP 的编辑操作以及控制器操作因“超过 200 个文件和文件夹”而被拒绝的问题。
- 修复了当 iOS 短暂未能报告当前 Wi-Fi 网络时，SSID 挂起状态提前结束的问题。这会导致 Surge 在网络再次变化（例如切换蜂窝数据时）之前一直保持活动状态。
- 修复了一个问题：仅使用 `#!include` URL 的配置文件曾被显示为受管理的配置文件，导致“立即更新”失败并提示“(null)”。现在，该配置文件将显示为已链接的配置文件。
- 修复了模块类别的卡片在折叠或展开时显示异常的问题。
- 修复了在策略组卡片页面上切换规则集后，规则集栏滚动回顶部导致所选规则集被隐藏的问题。

### Surge tvOS

- 图标现已与 Surge iOS 保持一致，包括起始页面上的外部资源、MitM 和 Rewrite。
- 从 iOS 同步其他改进。

## [#474](https://t.me/SurgeTestFlightFeed/474) · 2026-11-30

### Beta 更新

#### Surge 引擎

- 全新 Web 仪表盘：由 HTTP API 在 /web/ 路径提供的仪表盘已从头开始重写，并取代了 yasd。该仪表盘涵盖策略组、请求、流量、HTTP 捕获、规则集（支持编辑）、DNS、模块、脚本、配置文件、外部资源、设备和设置。新的 HTTP API 端点 `GET /v1/traffic/speed` 返回当前速度及其过去一分钟的数据。HTTP API 的配置文件部分端点现在也适用于 iOS 和 tvOS。
- 日志级别、日志文件大小限制、CPU 和内存调试选项以及 Ponte 调试通知现在均为每个设备的设置，而非配置文件的设置，因此已同步、共享或受管理的配置文件不再将这些设置应用于每台设备。当配置文件保存时，`loglevel`、`log-file-size-limit`、`debug-cpu-usage` 和 `debug-memory-usage` 配置文件键将被忽略并移除。请在 Mac 上的“设置”中的“诊断设置”新选项卡中，或 iOS 上的“更多”下的“诊断”页面中设置这些选项；对于 HTTP API，可使用 `surge-cli diagnostic-setting`、`GET`/`POST /v1/diagnostic-settings`，也可使用 MCP 工具。通过 set-log-level 更改的日志级别现在会被保留，无效的级别则会被拒绝。
- Tailscale 策略新增 `magic-dns-short-name` 选项，Mac 和 iOS 编辑器中也新增了一个 MagicDNS 短名称开关：像 `nas` 这样的纯节点名称也能通过 tailnet 进行解析和路由，而不仅仅是完整的 MagicDNS 名称。该选项默认关闭，因为节点的名称会占用您局域网中相同的纯名称。
- 新生成的中间人 CA 现在使用 ECDSA P-256 密钥，而非 RSA-2048，其名称为“Surge Generated CA <ID> (ECDSA P-256)”。主机证书使用与 CA 相同的密钥类型，因此现有的 RSA CA 仍可像以前一样正常工作。
- 现在可以将密钥库项目导出为文件，在 Mac 上会显示“另存为”面板，在 iOS 上会显示“共享”表单。同时会显示 PKCS #12 密码短语。
- 修复了在配置文件引用了带有 `ca-keystore-name` 的 keystore CA 时，生成或导入 MitM CA 后旧 CA 仍被使用的问题。
- SSH 策略现在优先使用后量子混合密钥交换 mlkem768x25519-sha256（OpenSSH 10 的默认选项），对于不支持该协议的服务器则回退到 curve25519-sha256。
- WireGuard 和 Tailscale 的 TCP 连接现在能更快地从丢包中恢复，因此在有丢包或高延迟的路径上进行上传时速度更快，也更不容易中断。
- 修复了在使用 WireGuard 和 Tailscale 策略组时出现的崩溃循环问题，例如，当服务器响应一个极小的 TCP 窗口时，通过 Tailscale 出口节点发送的纯 HTTP 请求会出现此问题。
- 修复了基于 HTTP/2 的代理连接（XHTTP over HTTP/2、VLESS gRPC、TrustTunnel 和 HTTP/2 CONNECT）在流被取消或某个流停止读取后速度变慢并最终停滞的问题。现在，当服务器正常关闭时，打开的流会完成，而不会立即被中断。
- Fixed a crash with XHTTP stream-one when a TLS session tunnelled through it closed.
- 修复了在评估规则时，HTTP/2 客户端连接关闭后仍有请求被发送到上游的问题。
- DEVICE 策略组的延迟测试现在会通过连接实际使用的同一局域网或互联网路径对设备进行 ping 测试，因此其结果可以与 WireGuard 和 Tailscale 的延迟进行比较。此前，该测试会建立一条完整的 Ponte 连接并发起一次 HTTP 请求。
- 当 `#!include` URL 尚未下载时，现在错误信息会指明该 URL 并说明如何下载，而不仅仅是显示“关联的配置文件尚未就绪”。
- 现在，大型远程图标（例如来自大型图标集的策略组图标）在加载和缓存时会进行缩放，并且每次只会从每个主机下载少量图标。这解决了在使用大型图标集时图标选择器出现延迟和崩溃的问题。在 Mac 上，动画图像会保留其动画效果。

#### Surge Mac

## [#473](https://t.me/SurgeTestFlightFeed/473) · 2026-11-30

### Beta 更新

#### Surge 引擎

- 全新 Web 仪表盘：由 HTTP API 在 /web/ 路径提供的仪表盘已从头开始重写，并取代了 yasd。该仪表盘涵盖策略组、请求、流量、HTTP 捕获、规则集（支持编辑）、DNS、模块、脚本、配置文件、外部资源、设备和设置。新的 HTTP API 端点 `GET /v1/traffic/speed` 返回当前速度及其过去一分钟的数据。HTTP API 的配置文件部分端点现在也适用于 iOS 和 tvOS。
- 日志级别、日志文件大小限制、CPU 和内存调试选项以及 Ponte 调试通知现在均为每个设备的设置，而非配置文件的设置，因此已同步、共享或受管理的配置文件不再将这些设置应用于每台设备。当配置文件保存时，`loglevel`、`log-file-size-limit`、`debug-cpu-usage` 和 `debug-memory-usage` 配置文件键将被忽略并移除。请在 Mac 上的“设置”中的“诊断设置”新选项卡中，或 iOS 上的“更多”下的“诊断”页面中设置这些选项；对于 HTTP API，可使用 `surge-cli diagnostic-setting`、`GET`/`POST /v1/diagnostic-settings`，也可使用 MCP 工具。通过 set-log-level 更改的日志级别现在会被保留，无效的级别则会被拒绝。
- Tailscale 策略新增 `magic-dns-short-name` 选项，Mac 和 iOS 编辑器中也新增了一个 MagicDNS 短名称开关：像 `nas` 这样的纯节点名称也能通过 tailnet 进行解析和路由，而不仅仅是完整的 MagicDNS 名称。该选项默认关闭，因为节点的名称会占用您局域网中相同的纯名称。
- 新生成的中间人 CA 现在使用 ECDSA P-256 密钥，而非 RSA-2048，其名称为“Surge Generated CA <ID> (ECDSA P-256)”。主机证书使用与 CA 相同的密钥类型，因此现有的 RSA CA 仍可像以前一样正常工作。
- 现在可以将密钥库项目导出为文件，在 Mac 上会显示“另存为”面板，在 iOS 上会显示“共享”表单。同时会显示 PKCS #12 密码短语。
- 修复了在配置文件引用了带有 `ca-keystore-name` 的 keystore CA 时，生成或导入 MitM CA 后旧 CA 仍被使用的问题。
- SSH 策略现在优先使用后量子混合密钥交换 mlkem768x25519-sha256（OpenSSH 10 的默认选项），对于不支持该协议的服务器则回退到 curve25519-sha256。
- WireGuard 和 Tailscale 的 TCP 连接现在能更快地从丢包中恢复，因此在有丢包或高延迟的路径上进行上传时速度更快，也更不容易中断。
- 修复了在使用 WireGuard 和 Tailscale 策略组时出现的崩溃循环问题，例如，当服务器响应一个极小的 TCP 窗口时，通过 Tailscale 出口节点发送的纯 HTTP 请求会出现此问题。
- 修复了基于 HTTP/2 的代理连接（XHTTP over HTTP/2、VLESS gRPC、TrustTunnel 和 HTTP/2 CONNECT）在流被取消或某个流停止读取后速度变慢并最终停滞的问题。现在，当服务器正常关闭时，打开的流会完成，而不会立即被中断。
- Fixed a crash with XHTTP stream-one when a TLS session tunnelled through it closed.
- 修复了在评估规则时，HTTP/2 客户端连接关闭后仍有请求被发送到上游的问题。
- DEVICE 策略组的延迟测试现在会通过连接实际使用的同一局域网或互联网路径对设备进行 ping 测试，因此其结果可以与 WireGuard 和 Tailscale 的延迟进行比较。此前，该测试会建立一条完整的 Ponte 连接并发起一次 HTTP 请求。
- 当 `#!include` URL 尚未下载时，现在错误信息会指明该 URL 并说明如何下载，而不仅仅是显示“关联的配置文件尚未就绪”。
- 现在，大型远程图标（例如来自大型图标集的策略组图标）在加载和缓存时会进行缩放，并且每次只会从每个主机下载少量图标。这解决了在使用大型图标集时图标选择器出现延迟和崩溃的问题。在 Mac 上，动画图像会保留其动画效果。

#### Surge Mac

---

## 中文翻译

新增内容由 **Index-Translate** 自动翻译，缓存于 [`translations.json`](translations.json)。

代码、版本号和链接会先换为占位符；配置键、命令名等标识符由提示规则要求原样保留。译文通过格式与占位符校验后才使用。

当前窗口内没有待译条目。
