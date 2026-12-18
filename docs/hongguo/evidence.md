# 红果诊断 · 证据与限制

[安装与回退](../../Surge/Advertising/readme.md) · [主机](hosts.md) · [隐私](privacy.md) · [证据](evidence.md) · [来源](sources.md) · [验证](verification.md)

原22个新增候选来自红果短剧 iOS 7.4.3 / 构建 7.4.3.33 的离线 IPA 报告，包标识 `com.phoenix.video`，文件 SHA-256 `37118984f159cc2ac8e30654d35196ea31dbf0e829b2bf081df9fd00ee74b036`。广告调度依据包内 `tnc.json`，其余依据主程序完整 URL 或相对路径字符串。未包含 BOE、byted.org 开发测试域名，也没有把所有 SDK 字符串当作实际生产请求。服务端调度仍可能新增主机，本清单不承诺覆盖所有运行时地址。

本版新增精确主机 `webcast5-open-lf.douyin.com` 来自用户设备请求记录，记录显示DIRECT/QUIC；这仅支持加入主机候选，不确认其具体路径或响应内容。既有 `/room/enter/`、`/room/info/`、`/room/enter_preload/`、`/webcast/openapi/feed/`、`/webcast/content_open/feed/` 依据IPA静态字符串，对新主机的组合仍是待验证匹配。

新增固定字段名为 `room`、`room_info`、`live_info`、`live_room`、`webcast_info`、`jump_info`、`jump_type`、`navigation`、`schema`。它们是**有限名称假设，不是已从真实响应验证的导航字段**。日志标记 `candidate=unverified-live-navigation`，仅输出类型及出现次数（有记录即说明遍历时存在），不输出字段值、URL、ID或这些对象的任意子字段摘要。字段出现也不证明控制跳转；字段值变化不会用于结构指纹。本次没有新增 `room_id`、`user_id` 或URL字段采集。

保留的 `/novel/player/video_detail/v1/` 来自 [Android HgApp::detail 源码](https://github.com/ziyu4huang/guoapp/blob/76304b2f1ae41b352d629758637a0bf1b60aeb0c/src/hgapp.rs#L223)，iOS 是否调用仍未确认。旧版目标字段为 `enable_insert_ad`、`disable_insert_ad`、`insert_ad_rit_type`、`video_patch_ad_config`、`ad_duration`、`ad_repeat_info` 和待验证的 `chapter_middle_ad_config`。静态字符串不能给出可靠的广告枚举值或真实响应映射。没有主动请求应用在线接口或运行IPA；新主机的HTTPS回退、响应结构及WSS仍无真机验证。

Surge 依据：[请求脚本](https://manual.nssurge.com/scripting/http-request.html)、[响应脚本](https://manual.nssurge.com/scripting/http-response.html)、[MITM](https://manual.nssurge.com/http/mitm.html)、[脚本与缓存](https://manual.nssurge.com/scripting/overview.html)。
