# 红果诊断 · 精确主机与诊断层级

[安装与回退](../../Surge/Advertising/readme.md) · [主机](hosts.md) · [隐私](privacy.md) · [证据](evidence.md) · [来源](sources.md) · [验证](verification.md)

## API 候选（5）

```text
api3-normal.fqnovel.com
api5-normal.fqnovel.com
api3-normal-lq.fqnovel.com
api5-normal-lq.fqnovel.com
api5-normal-sinfonlinea.fqnovel.com
```

## 广告接口与包内调度候选（10）

```text
ad.zijieapi.com
ads.zijieapi.com
ads3-normal.zijieapi.com
ads5-normal.zijieapi.com
ads3-normal-lf.zijieapi.com
ads3-normal-hl.zijieapi.com
ads3-normal-lq.zijieapi.com
ads5-normal-lf.zijieapi.com
ads5-normal-hl.zijieapi.com
ads5-normal-lq.zijieapi.com
```

## 直播 API 主机候选（4）

```text
webcast.amemv.com
webcast-open.amemv.com
webcast-open.douyin.com
webcast5-open-lf.douyin.com
```

## 直播搜索 HTTPS 候选（1）

```text
search.amemv.com
```

## WSS 消息候选（2）

```text
webcast100-ws-open.douyin.com
webcast100-ws-c.amemv.com
```

## 直播静态资源候选（6）

```text
lf-webcast-gr-sourcecdn.bytegecko.com
lf-webcast-sourcecdn-tos.bytegecko.com
lf1-webcastcdn-tos.douyinstatic.com
lf3-webcastcdn-tos.douyinstatic.com
lf6-webcastcdn-tos.douyinstatic.com
lf9-webcastcdn-tos.douyinstatic.com
```

所有 33 个主机只追加为 MITM 候选。MITM 是**整台设备、按主机**生效，不局限于红果或下列路径，可能涉及同主机的其他应用、正常业务和账号流量。脚本不记录这些内容，但 Surge 的其他抓包/日志设置仍可能保留它们；不要导出完整流量。MITM 会增加 TLS/CPU/内存成本；Surge 的默认 `auto-quic-block` 机制可对命中 MITM 的 QUIC 促使回退，但主配置是否沿用默认值未知。新增主机在设备记录中出现的是 QUIC；是否回退 TCP、完成解密及兼容证书固定都未实测，不能保证加名单就会有响应日志。本模块不改这些全局设置，也没有手机耗电/延迟实测。

- `红果诊断-请求(广告与直播33主机)` 不读取请求头、请求正文或响应，只记录固定主机和预定义类别：`player-detail`、`ad-api`、`app-api`、`live-api`、`live-search`、`live-message-poll`、`live-message-handshake-candidate`、`live-asset`、`other-on-approved-host`。原始路径与查询都不输出。另用固定 `endpoint` 标签区分 `ad-live-cmm`、`ad-patch`、`live-room-enter`、`live-room-info` 等白名单端点，未知路径仍只给固定大类，不输出路径值。
- `红果诊断-响应(API结构)` 只在下列候选 API 返回时缓冲至多 256 KiB，检查 JSON 中旧版7个广告候选字段及9个待验证直播导航字段的脱敏位置、类型和计数，以及合法 HTTP 状态码（无法识别时为 null），不输出值，不把字段存在当成控制广告的证明。
- `/webcast/im/` 消息轮询、两个 WSS 主机和六个资源主机**不进入正文脚本**。WSS 标签最多表示请求层候选，不证明握手成功、没有观察 WebSocket 帧，更不是视频流地址。JS、图片、媒体和聊天正文都不检查。

正文候选范围：

- 在 Surge 日志搜索 `[HongGuo] album-ad-settings`。设置端点每次脚本触发都输出一条带前缀的 JSON，独立于日志预算、去重与存储；超出模块响应大小限制时 Surge 可能不调用响应脚本。`https://ib.snssdk.com/api/ad/preload_ad/v3/` 每次请求输出 `[HongGuo] ad-preload-v3`，手动摘要中的同名条目保存最近请求 UTC 时间。预加载诊断不读取正文或查询参数值。其余端点仍采样。冷启动后运行手动摘要，查看 `album-ad-settings` 中的最近请求、响应、解析及字段命中时间。`lastFieldHit` 保留最近一次命中的脱敏路径与类型，可能早于本次启动。冷启动设置测试：仅观察 `https://is.snssdk.com/service/settings/v3/`，日志标签 `album-ad-settings`。响应只保留 `enable_video_album_ad` 的路径和类型，未知层级记作 `*`。未命中、超限、缓存及证书固定均不能证明该开关不存在。
- 自动切集与手动选集对照时，记录两个操作的本地时间。`player-dynamic-data` 标记 5 个 fqnovel 主机的 `/novel/player/multi_video_detail/dynamic_data/v1/`，`ad-patch-plan` 标记这些主机及已列广告主机的 `/reading/commerceapi/ad/patch_plan/v数字/`。两类记录使用 control 采样预算，摘要中的 control 包含贴片计划。响应可识别 `series_patch_ad_config`、`enable_back_patch_ad`、`short_video_patch_ads_list` 的结构；样本不包含字段值。缓存、去重或已有 REJECT 都可能导致没有第二条记录。
- 5 个 fqnovel 主机同时观察 `/novel/player/multi_video_detail/v1/`、`/reading/playlet/shortbuy_api/get_aigc_to_live_card/v1/` 和原有的 `/novel/player/video_detail/v1/`。
- 广告主机及 5 个 fqnovel 主机同时观察 `/openapi/ad/v1/live_cmm/` 和原有的 `/api/ad/v1` 与明确广告子路径（banner、inspire、patch、inspire_preload、inspire_send、aggregate、live_cmm、召回、反馈/举报）；`/api/ad/splash/novelapp/v15/`、`/api/ad/splash/stock/realtime/v15/`、`/api/ad/union/sdk/get_ads/`、`/api/incentive/marketing/done`、`/reading/reader/bonus/ad_reward/v数字/`、`/reading/commerceapi/ad/delivery_plan/v数字/`。
- 4 个直播 API 主机上的 feed、openapi/feed、content_open/feed，以及 room/enter、room/info、room/enter_preload、room/realtime_status_center/info，允许有无 `/webcast` 前缀。
- `search.amemv.com/aweme/v1/live/search/`。

相对路径与不同主机的组合只是诊断匹配候选，不是确认调用链。未知路径只产生固定 `other-on-approved-host` 类别，不读正文。匹配正则是具体实现边界。

**保留拦截的影响：** `ad.zijieapi.com`、`ads.zijieapi.com` 与 `ads*-normal*` 等 REJECT 继续生效，这些被拦请求没有广告响应可供结构采样。若 `pre-matching` 提前拒绝，连请求脚本也可能不执行。加到 MITM 不等于放行，也不保证每个主机都有日志。设置路径例外只在本模块内部优先，其他模块的提前拒绝仍可能阻断它。
