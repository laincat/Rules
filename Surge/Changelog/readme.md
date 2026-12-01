# Surge Telegram 每周更新日志（自动生成）

> 数据来源：[@SurgeTestFlightFeed](https://t.me/SurgeTestFlightFeed)。
> 本页只汇总最近 7 天的 Telegram 公告，并自动生成中文翻译。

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

## [#472](https://t.me/SurgeTestFlightFeed/472) · 2026-11-26

### 关于 Tailscale 管理控制台中“有可用的安全更新”通知

一些用户注意到，Tailscale 管理控制台将其 Surge 设备标记为“有安全更新可用”，并建议更新到 Tailscale 1.104.7。

本通知不适用于 Surge。Surge 对 Tailscale 的支持是对其协议的独立实现，其中不包含任何来自官方 Tailscale 客户端的代码。Tailscale 客户端某个版本中修复的安全问题，其代码 Surge 并未包含。

管理控制台中显示的版本（例如 `1.104.1-Surge-iOS-6.0.1-4037`）并非 Surge 中任何运行代码的版本。Surge 仅为了兼容而报告官方风格的版本号：Tailscale 控制平面会根据客户端版本决定授予哪些功能，如果没有识别到有效版本，就会将该设备视为过时的客户端并拒绝授予这些功能。然后，管理控制台会将该版本与最新的官方发布版本进行比较，从而触发此通知。

最新的 beta 版本现在会报告 1.104.7，因此更新后该通知将不再出现。每当 Tailscale 发布新版本时，该通知可能会再次出现，您可以放心忽略。

## [#471](https://t.me/SurgeTestFlightFeed/471) · 2026-11-26

### Beta 更新

#### Surge 引擎

- 现在，WireGuard 部分可以从密钥库中获取其私钥，只需使用 `private-key-keystore-name`，而无需内联写入 `private-key`。该密钥将保留在设备的钥匙串中，而不会进入配置文件，因此跨设备同步的配置文件可以在每台设备上使用不同的密钥。Mac 和 iOS 上的密钥库界面可以添加 WireGuard 私钥并显示其公钥，WireGuard 编辑器也可以选择该密钥。如果无法读取密钥（例如在设备首次解锁前），错误信息会指明密钥库项目的名称，策略组将在下一次连接或测试时重试。
- Tailscale 部分新增 `listen-port` 选项，该选项在 Mac 和 iOS 编辑器中也可用：Surge 的直接 UDP 连接将使用此端口，而非随机端口，因此没有 UPnP 的路由器也能为它们保留固定的端口转发规则。如果该端口无法使用，Surge 将回退到随机端口并显示警告。
- 修复了与 Tailscale App Connector 域的连接问题，尤其是那些 IP 地址频繁变更的域，由于 DNS 查询从未送达连接器而导致超时的情况。
- 修复了由 Tailscale 控制服务器发送、但没有 tailnet 路由覆盖的 DNS 查询（例如公共的 [ts.net](http://ts.net/) 解析器）始终超时的错误。现在，这些查询会像官方客户端一样，通过常规网络发送。您自己的 `dns-server` 仍会通过隧道发送。
- 修复了智能组升级时将包含 REJECT 等内置策略的 url-test 或 load-balance 策略组进行转换的问题，该问题曾导致配置文件无法激活。现在，此类策略组将保留其类型，并且在无法转换任何策略组时，将不再提供升级选项。

#### Surge iOS

- “模块”页面现在默认再次将每个类别显示在独立的、可折叠的卡片上，卡片顶部显示其标题和已启用模块的数量。轻点标题即可折叠或展开卡片；折叠后的类别状态会被记住。您仍可在“更多”菜单的“显示类别为”下找到类别栏。
- 事件、网络诊断和 Ponte 诊断现在将遵循“设置”中为 Surge 选择的语言，而非系统语言。
- Fixed the full-size policy group cards overflowing under the vertical status bar on iPhone Duo.

## [#470](https://t.me/SurgeTestFlightFeed/470) · 2026-11-25

### Beta 更新

#### Surge 引擎

- [Map Local] 规则中，若其数据为远程文件，则现在支持 `update-interval`，例如 RULE-SET: 0 可保留 24 小时默认值，而负值则会禁用自动更新。此前，文件会每 24 小时强制刷新一次，且保存规则时会丢弃该选项。现在，两个编辑器都为远程文件提供了间隔时间设置。
- 修复了 `script-update-interval=-1`（在 iOS 脚本编辑器中禁用）不再阻止远程脚本更新的问题。

#### Surge Mac

- 内联和本地文件规则集中的规则集条目现在都带有可编辑的注释，并且规则集内容表中新增了一列“注释”。

#### Surge iOS

- 修复了 Wi-Fi 地址变更后（例如在同一网络上获得新的 DHCP 租约，或 Wi-Fi 非主要网络接口时），Wi-Fi 访问（LAN 代理、外部控制器和 HTTP API）仍停留在旧地址，直到被切换的问题。
- 修复了“个人热点访问”在发生其他网络更改前无法检测到热点开启或关闭的问题。
- 现在打开已保存的捕获会话已是即时操作：最新的 300 个请求会立即显示，其余请求则在后台加载，而不会因大型会话导致应用冻结数秒。待整个会话加载完成后，相册模式和导出功能即可使用。
- 内联和本地文件规则集中的规则集条目现在可以添加可编辑的注释。
- 当 VPN 停止时，日志簿和停止通知现在会说明原因。当另一个 VPN 接管时，日志簿和通知现在会在所有情况下（而不仅仅是部分情况下）说明这一点。
- 修复了上传的日志经常缺少诊断报告，或包含来自先前上传的陈旧报告的问题。
- 修复了在“开始”选项卡中隐藏“网络”卡片的问题，并从另一台设备（如 Apple TV）的远程控制页面中移除了“出站”模式控件。现在，卡片布局仅适用于本设备的“开始”选项卡。
- Map Local、URL、Header 和 Body Rewrite 编辑器的正则表达式字段现在使用带空格键的键盘，并且 Body Rewrite 的正则表达式和替换字段可接受任何语言的文本。
- 修复了全屏字段编辑器最后几行被键盘隐藏的问题。现在它还会保留字段的智能引号、短横线以及拼写检查设置。
- 修复了“配置文件”和“模块”页面上的垂直滚动有时会被误判为类别滑动的问题，导致列表在手指抬起前无法滚动。
- 修复了首次加载时策略组图标有时会被超大远程图片覆盖的问题。
- 修复了在文本查看器中选择编码时，选择器未关闭或其复选标记未更新的问题。

## [#469](https://t.me/SurgeTestFlightFeed/469) · 2026-11-24

### Beta 更新

#### Surge 引擎

- 修复了向 Tailscale 或 WireGuard 对等体发起的、目标端口拒绝连接的请求，在等待设置超时（Tailscale 为 20 秒）后以 503 错误失败的问题。现在这些请求会立即以“连接被拒绝”失败。在 `prefer-ipv6` 配置下，这会影响所有向仅监听 IPv4 的对等体服务发起的请求。
- 现在，当无法通过任何对等节点、子网路由或选定的出口节点访问 DNS 服务器（例如 `dns-server`、来自 tailnet 的解析器或 Split DNS 名称服务器）时，Tailscale 会发出警告。此前，对此类服务器的查询只有在 5 秒后才会超时。该警告会列出无法访问的服务器名称，并在这些服务器恢复可访问后消失。

#### Surge Mac

- 为 PROCESS-NAME 规则新增 `include-children` 选项，该选项也可在规则编辑器中使用：此规则还会匹配以应用名义发起的请求，例如应用启动的子进程（即使这些子进程来自其应用包之外的可执行文件）以及为其工作的系统服务（例如 WebKit Networking）。像 nsurlsessiond 这样的共享系统守护进程则不会归属到某个应用。
- 出站 TCP 连接现在重新使用 BSD sockets，而非 Network.framework。后者会将每个连接的接收缓冲区限制在约 7 MB，可能导致高延迟路径下的单连接下载速度减半。即使是大流量的多连接通信，仍无法耗尽内核的网络缓冲区：当客户端的读取速度慢于服务器的发送速度时，Surge 现在会限制在内核中等待的数据量。活动监视器不再将这部分 TCP 缓冲区内存计入 Surge。
- 修复了打开代理编辑器时发生的崩溃问题。

#### Surge iOS

- 修复了卡片样式中，展开卡片下方的策略组卡片上出现的黑色缺口。

---

## 中文翻译

新增内容由 **Index-Translate** 自动翻译，缓存于 [`translations.json`](translations.json)。

代码、版本号和链接会先换为占位符；配置键、命令名等标识符由提示规则要求原样保留。译文通过格式与占位符校验后才使用。

当前窗口内没有待译条目。
