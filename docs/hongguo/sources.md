# 红果模块的变更与许可核对

[安装与回退](../../Surge/Advertising/readme.md) · [主机](hosts.md) · [隐私](privacy.md) · [证据](evidence.md) · [来源](sources.md) · [验证](verification.md)

## 红果模块与来源核对

2026-12-08（诊断扩充）：`HongGuo.Diagnostic.sgmodule` 的 MITM 从 30 个主机扩到 33 个，
加入红果自身的 `hongguoduanju.com`、`hongguoapp.com`、`hongguosdk.com`；后两个在诊断版里
临时改为 DIRECT 才能看到请求，正文仍不读取。正式版规则不变。

2026-12-08：正式版和 Diagnostic 参考 [许舟「红果短剧去广告」v1.4.1](https://son.zhiaon.top/m/hongguo.sgmodule)
扩充到 86 条，补入红果自身广告域、广告调度 TNC、伪广告 CDN 与更多广告视频子域；
仍保持纯域名、无 MITM，不引入会连带影响抖音直播的 `webcast*-open*` 与整域 DIRECT。
取舍理由见 [Advertising/readme.md](../../Surge/Advertising/readme.md)。

2026-11-30：正式版和 Diagnostic 同步新增 `ad.zijieapi.com`、`ads.zijieapi.com` 两条精确 REJECT，
另补 `dig.bdurl.net`、`dig.zjurl.cn` 和 `ad.pangle.cn` 三个精确域名，当时共 50 条。前述两个 zijieapi 主机原为诊断候选，并见于 [qy-Ads-Rule](https://github.com/rssvcn/qy-Ads-Rule/blob/main/black.txt)。
原有规则顺序、正片与 API 例外、诊断脚本和 MITM 主机均不变。没有真机验证，不视为直播插播修复。

2026-11-19：[`HongGuo.Diagnostic.sgmodule`](../../Surge/Advertising/HongGuo.Diagnostic.sgmodule)
更新至 `2026.11.19.1`，保留正式版 45 条规则，临时追加 **28 个精确 MITM 主机**：
在原 4 个 fqnovel 主机之外保留 7.4.3 IPA 报告里的 22 个候选，加入 7.4.5 主程序的
`api5-normal-sinfonlinea.fqnovel.com` 与实际请求出现的 `webcast5-open-lf.douyin.com`，
直播候选与资源/消息按池独立采样；使用 Surge 原生脚本日志记录固定端点和待验证字段类型，附分池手动摘要。
请短时间复现后导出日志并停用，最长两天手动结束；**没有解除广告 REJECT，直播插播尚未修复**。
两模块不要同时启用，使用前阅读 [诊断条件、日志导出与回退说明](../../Surge/Advertising/readme.md)。
2026-11-02 的 51→45 条等价精简在这次诊断更新中保持不变。


[`HongGuo.sgmodule`](../../Surge/Advertising/HongGuo.sgmodule) 可单独启用，无需 MITM 或证书。
2026-10-28 补入 `pangolin-dsp-toutiao.com`、`pangolin-dsp-toutiao-b.com` 两个域名后缀，
以及 `log*-applog.fqnovel.com` 上报规则。依据是
[hongguo-lite 的拦截清单及交叉核对说明](https://github.com/k6nfmm7dbr-commits/hongguo-lite/blob/main/README.md)；
将其宽泛关键词收窄，补齐独立使用时的缺口。既有正片、图片、登录与评论例外保持原样。

下表保留 2026-10-28 核对的文件来源与当时的许可记录，日期按香港时间。2026-12-18 复查时，`egern-hongguo-adblock` 的仓库与规则直链均返回 404。该链接仅作历史归属记录，生成器不会在线导入它。

| 来源 | 文件最后提交 | 许可核对 | 可参考的增量与限制 |
|---|---|---|---|
| [egern-hongguo-adblock](https://github.com/bluee1111/egern-hongguo-adblock/blob/main/hongguo-adblock.yaml) | 2026-10-09 | 仓库 MIT | 现有主来源，保留 reading-ad 与正片 CDN 的区分。 |
| [hongguo-lite](https://github.com/k6nfmm7dbr-commits/hongguo-lite/blob/main/surge/hongguo-lite.sgmodule) | 2026-10-06 | 仓库 MIT | 本次三条规则的依据；Plus 版路径拦截需要 MITM。 |
| [LoonKissSurge 番茄规则](https://github.com/QingRex/LoonKissSurge/blob/main/Surge/番茄小说去广告.sgmodule) | 2025-11-14 | 未发现模块统一许可证；README 要求遵循原作者许可 | 可交叉核对 log3/5、rtlog3/5 上报；含风控、登录与直播相关拦截，不宜整份合入。 |
| [HongGuo-Surge-Native](https://github.com/doovvip/sublink-worker2/blob/main/surge-modules/HongGuo-Surge-Native.sgmodule) | 2026-09-05 | 仓库 MIT | 纯域名部分已有覆盖；额外路径拦截、下载/画质响应脚本需要 MITM，后两者上游仍标为实验。 |
| [zqzess FanQieNovel](https://github.com/zqzess/rule_for_quantumultX/blob/master/Surge/Module/FanQieNovel.sgmodule) | 2024-03-06 | 未发现仓库许可证 | 可作历史交叉核对；含 zijieapi 关键词、bytedance.com 整域及视频域拦截，不建议直接导入。 |
| [fanqienovel-adguardhome-rules](https://github.com/gitlawyercan/fanqienovel-adguardhome-rules/blob/main/fanqienovel.txt) | 2026-10-05 | 文件头及 README 声明 MIT，未发现所链接的 LICENSE 文件 | 重点参考正片、登录、评论白名单；额外统计/素材域和直播、风控拦截需请求记录验证，不自动搬入。 |

本次仅补入上述三条域名规则；其余来源用于交叉核对，不引入远程脚本、VIP 改写或证书固定绕过。
离线测试验证新规则、非目标域名边界、既有 DIRECT 和 reading-ad 首条命中；不能替代 Surge 内核或真机播放测试。
域名规则可能影响共用这些域名的其他字节系应用；拦截广告和上报也可能影响金币/奖励入口。
设备上应复测冷启动、连续播放、切集、封面、登录和评论，并查看实际命中记录。
与通用 Advertising 模块组合时，仍需留意其 pre-matching 规则；普通 DIRECT 无法覆盖提前命中的 REJECT。
