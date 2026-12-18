# 红果模块与广告 / 直播诊断

日常使用 [HongGuo.sgmodule](HongGuo.sgmodule)：86 条原生域名规则，无需 JS、MITM 或证书。正式版和 Diagnostic 均拦截 `ad.zijieapi.com`、`ads.zijieapi.com`、`ad.pangle.cn`，并拒绝 `dig.bdurl.net` 与 `dig.zjurl.cn` 两个 HTTPDNS 主机。后两条可能影响共用解析服务的其他应用；是否能使红果 iOS 改走系统 DNS 仍待实测。诊断版仅为下述设置路径追加临时 DIRECT 例外。

临时测试使用 [HongGuo.Diagnostic.sgmodule](HongGuo.Diagnostic.sgmodule)，模块版本 `2026.12.08.2`（诊断脚本 `2026.12.08.1`）。检查前先阅读[主机清单](../../docs/hongguo/hosts.md)和[日志隐私与采样限制](../../docs/hongguo/privacy.md)。诊断会对整台设备的 33 个精确主机启用 MITM 候选，可能影响其他应用。静态候选不能证明真实设备会访问或成功解密。

## 安装、更新与回退

- [正式版固定下载地址](https://github.com/laincat/Rules/releases/latest/download/HongGuo.sgmodule)
- [Diagnostic 固定下载地址](https://github.com/laincat/Rules/releases/latest/download/HongGuo.Diagnostic.sgmodule)
- [诊断脚本](HongGuo.Diagnostic.js) / [手动摘要脚本](HongGuo.Diagnostic.Report.js)

1. 停用正式版，导入或更新 Diagnostic，再启用。二者不要同时启用。若已装旧诊断版，更新模块并刷新远程脚本；脚本 URL 已带本版查询标记以避免沿用旧缓存。确认模块脚本名显示“33主机”，并用日志里的 `version=2026.12.08.1` 核对实际运行版本。只刷新JS而不更新旧模块不会补上新主机。
2. 手机必须已有正确配置和信任的 Surge MITM 证书，并启用对应功能。模块仅使用 `hostname = %APPEND%`，不会开启全局 MITM、安装证书或更改 TLS 验证。**不要为了诊断关闭 TLS 验证。**
3. 与其他模块同用时核对最终生效规则和脚本优先级；`Advertising.sgmodule` 的 `pre-matching` 仍可能提前拒绝。Surge 每个请求、每个响应分别只执行第一个匹配脚本；本诊断也可能抢先覆盖其他请求/响应脚本。不要盲目调序来覆盖其他脚本，先查冲突。
4. 更新后立即短时间复现“开屏、原有广告触发场景、正片切进直播间”，记下手机本地时间、集数和操作，事件发生后及时导出日志并查看摘要剩余额度。不需要为了诊断点击广告、支付或发送聊天消息。若出现请求失败、播放异常或证书固定问题，立即停用 Diagnostic，恢复正式版。
5. 测试结束立即停用，**最长两天后手动停用**，再启用正式版。本模块没有自动到期关闭功能。停用后它追加的主机与脚本不再生效；其他配置本来存在的 MITM 主机不变，也不会删除 Surge 证书。日志可在 Surge 中清理，本版使用8个有界本地状态键，总上限36 KiB，不保存正文；旧版状态不会被主动删除或当作新版计数使用。

## 一处复制摘要与详细日志

在 Surge 脚本列表手动运行 `红果诊断-摘要(手动运行)`，打开该脚本日志，复制最新的 `hongguo-local-summary` JSON。摘要分开显示 control、ad、background 的请求/结构/失败采样计数、最近观察/记录时间、当天日志预算、失败/限额采样概况，以及无观察、旧日期、状态不可用等固定状态。它只读本地状态，不上传、不清空、不重置日志预算；这是**现场摘要，不是完整历史**，不能证明模块安装后已经正常解密。

出现跳直播时，另外复制对应时段的 `红果诊断-请求(广告与直播33主机)` 和 `红果诊断-响应(API结构)` 脚本日志，附上大致本地时间和时区。日志按一行一个 JSON 输出，Surge 可能加时间前缀。主交付是“请求”和“响应”两份原生脚本日志文件，摘要为可选辅助。打开 Surge 的“日志 → 脚本日志”，找到上述名称，使用该版本提供的分享/导出操作；若没有该入口，复制日志全文保存为 `.txt` 再发送。没有在你的手机上验证具体按钮或生成实际文件，因此这里不提供虚构的文件路径。只分享这三个脚本的日志，**不要分享完整抓包、请求详情、请求/响应正文、Cookie、Token 或配置文件**。模块没有设置 `debug=true`，不主动将脚本日志镜像进请求详情。

详细事件文件直接使用 Surge 原生 `console.log` 按脚本名称保存的日志，方便分别导出；没有引入网页面板、浏览器存储或第三方反馈上传。

## 精确主机与诊断层级

[33 个主机、请求类型与正文匹配范围](../../docs/hongguo/hosts.md)

## 隐私、性能与计数边界

[日志字段、采样额度、冷却时间和并发限制](../../docs/hongguo/privacy.md)

## 证据与限制

[设备记录、IPA 候选和字段假设](../../docs/hongguo/evidence.md)

## 精简覆盖与验证

[等价覆盖、离线测试命令和 Surge 手册](../../docs/hongguo/verification.md)

[历次更新与上游许可核对](../../docs/hongguo/sources.md) · [通用广告模块](Advertising.sgmodule) · [BilibiliPlus](BilibiliPlus/readme.md)
