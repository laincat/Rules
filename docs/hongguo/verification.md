# 红果诊断 · 精简覆盖与验证

[安装与回退](../../Surge/Advertising/readme.md) · [主机](hosts.md) · [隐私](privacy.md) · [证据](evidence.md) · [来源](sources.md) · [验证](verification.md)

| 删除的规则 | 更早的同策略覆盖 |
|---|---|
| `v*-reading-videocdn*.qznovelvod.com` DIRECT | `v*-reading-video*.qznovelvod.com` DIRECT |
| `*-fq-tts.fqnovelvod.com` DIRECT | `fqnovelvod.com` DOMAIN-SUFFIX DIRECT |
| `ads*-normal-lq.zijieapi.com` REJECT | `ads*-normal-*.zijieapi.com` REJECT |
| `v*-bd-daily-reading-ad.qznovelvod.com` REJECT | `v*-reading-ad.qznovelvod.com` REJECT |
| `v*-se-daily-reading-ad.qznovelvod.com` REJECT | `v*-reading-ad.qznovelvod.com` REJECT |
| `v*-se-sjy-daily-reading-ad.qznovelvod.com` REJECT | `v*-reading-ad.qznovelvod.com` REJECT |

保留 `p3-ad-sign.byteimg.com` 的早期 DIRECT，保留广告视频 REJECT 在 `qznovelvod.com` 兜底 DIRECT 之前，也保留明确的 `n98-v-readingvideo` 例外和覆盖更多变体的 pangolin API 规则。

自动测试包含通配符语言包含证明、原始与精简规则的差分回归、诊断版规则一致性，以及Node VM中的日志隐私、时间滚动、预算、异常和透传模拟。本版另覆盖33主机四处名单一致、资源/消息/未知/广告与control隔离、背景预算耗尽/损坏、各池冷却与跨日、type-only直播标签、状态摘要，以及可复现并发旧状态读入的限制模型。这些不是 Surge 真机测试；真实接口是否命中、证书固定、播放及脚本冲突仍需本次手机测试。

```sh
python -m unittest discover -s tools/tests -p 'test_hongguo_modules.py' -v
node tools/tests/hongguo_diagnostic.test.cjs
```

Surge 依据：[域名规则](https://manual.nssurge.com/rules/domain.html)、[响应脚本与大小限制](https://manual.nssurge.com/scripting/http-response.html)、[脚本匹配、路径及日志](https://manual.nssurge.com/scripting/overview.html)。
