# Mihomo Alpha 每周提交摘要（自动生成）

> 数据来源：[MetaCubeX/mihomo Alpha](https://github.com/MetaCubeX/mihomo/tree/Alpha)。
> 本页只汇总最近 7 天的 Alpha 提交，并自动生成中文翻译。
> Alpha 是开发分支，不代表已经进入稳定版。

## 本周概览

- 新功能：2 条
- 修复：12 条
- 维护：22 条

## 新功能

- [75eb788](https://github.com/MetaCubeX/mihomo/commit/75eb78894ef3dd851b39f262baaa28985f32e864) · 2026-12-29 · 为 hysteria2 出站和监听器添加 webrtc obfs (#3704)
- [3f82d2b](https://github.com/MetaCubeX/mihomo/commit/3f82d2bf75c61a68b107849b74b1393fa91ddfab) · 2026-12-29 · 添加对 Tsubasa v2 Streams 出站和监听的支持

## 修复

- [4629332](https://github.com/MetaCubeX/mihomo/commit/4629332adae24aa39b5d6668364e76c4978a1da7) · 2026-12-31 · 当多个过滤器匹配时，策略组中出现重复代理 (#3729)
- [80aa908](https://github.com/MetaCubeX/mihomo/commit/80aa9083e29289ec06f1d074ef3bf471b5c7cb47) · 2026-12-30 · 在没有 h2 的情况下，不要通过 WebSocket 的 ClientHello 发送 ALPS (#3724)
- [6e1522f](https://github.com/MetaCubeX/mihomo/commit/6e1522f8dfe346fb1fb43766d35283ce424406ab) · 2026-12-30 · 使 vless 加密的 0-RTT 票据过期时间保持为墙钟时间 (#3722)
- [fb6f531](https://github.com/MetaCubeX/mihomo/commit/fb6f531e2874dc0d7c85985a2bf950b36cefadf9) · 2026-12-30 · 在 xhttp 标头中遵循 Chrome 和 Firefox 的两周发布周期 (#3725)
- [c37e1a3](https://github.com/MetaCubeX/mihomo/commit/c37e1a33471fcdb5b59bf23dad17e30edb610e79) · 2026-12-30 · ReadFrom 中的 tuicv4 崩溃问题 (#3719)
- [399800c](https://github.com/MetaCubeX/mihomo/commit/399800c71b7a99a3f2888ea0a8a135662c03e0de) · 2026-12-29 · 路径上的相同时间戳会导致服务器持续拒绝流迁移
- [e0859c4](https://github.com/MetaCubeX/mihomo/commit/e0859c46c2463816e39ebeed83a15f5d776e0244) · 2026-12-29 · ARM64 平台上由融合乘减指令引起的浮点精度差异问题
- [cb2c183](https://github.com/MetaCubeX/mihomo/commit/cb2c183b20bfbae2e38d8cec46d79a7a48aa5a2e) · 2026-12-28 · 视觉模块中未初始化的填充 (#3700)
- [943c31f](https://github.com/MetaCubeX/mihomo/commit/943c31faeeba187981629e93458338c8c36ad4d4) · 2026-12-25 · 避免在 masque 重新连接时泄露 TUN 读取器协程
- [500a0d7](https://github.com/MetaCubeX/mihomo/commit/500a0d72d068ecd7ded5a67f3c663dcefe4b35b9) · 2026-12-25 · 在弱字符串解码中将浮点数格式化为纯小数 (#3682)
- [d3dadab](https://github.com/MetaCubeX/mihomo/commit/d3dadabf36a8bc9b957f3b023e2b41d47cc17cd0) · 2026-12-24 · 在转换器中保留木马 ws 共享链接的主机参数 (#3674)
- [6de5b6e](https://github.com/MetaCubeX/mihomo/commit/6de5b6e50cf927844568f713a3d229437b844e6e) · 2026-12-24 · 当省略 polling-interval-initial 时，避免 mekya 进入忙循环 (#3679)

## 维护

- [1a4ea55](https://github.com/MetaCubeX/mihomo/commit/1a4ea55f2da072a55753c0bcd81e6b0a333b6562) · 2026-12-31 · 在 Tsubasa 中使用现有的系数表执行 fec 计算
- [4cb8514](https://github.com/MetaCubeX/mihomo/commit/4cb85144ac6a58518806046f4caf80ea079bab9f) · 2026-12-31 · 在 Tsubasa 中使用批量矩阵计算执行 fec 计算
- [341c0dd](https://github.com/MetaCubeX/mihomo/commit/341c0ddb0d98fb8364b3d56bcb5c81ffa5308af2) · 2026-12-31 · 在 Tsubasa 中使用自定义矩阵合并执行 FEC 计算
- [b7eabbe](https://github.com/MetaCubeX/mihomo/commit/b7eabbebe9a45c84b70f8a60b76b19f262d3a28f) · 2026-12-31 · 在 Tsubasa 中通过 Reed-Solomon 提升 FEC 速度
- [cbfc624](https://github.com/MetaCubeX/mihomo/commit/cbfc624409722e88c214deed0baeadd9d04c5f76) · 2026-12-31 · 在 Tsubasa 中适配部分上游协议更新
- [0395b9c](https://github.com/MetaCubeX/mihomo/commit/0395b9cf8e828dcbaf2481cc6bb27a820783dd60) · 2026-12-30 · 从我们的分叉中移除未使用的 dit
- [a3ef353](https://github.com/MetaCubeX/mihomo/commit/a3ef353b262dec22d107afe96b8849845e693b20) · 2026-12-30 · 重写 Tsubasa 中的部分内部函数
- [518a9b5](https://github.com/MetaCubeX/mihomo/commit/518a9b516e052b5d177cfc22c6e63fd639efd7ff) · 2026-12-30 · 在 Tsubasa 中适配部分上游协议更新
- [5b58931](https://github.com/MetaCubeX/mihomo/commit/5b58931155155927364b7a7f8ec25bb4e042ad7b) · 2026-12-30 · 在 Tsubasa 中始终统一使用 net.PacketConn
- [5ba4ac3](https://github.com/MetaCubeX/mihomo/commit/5ba4ac3567feda1bee475c156cb8ba00d9614a22) · 2026-12-30 · 重写 Tsubasa 中的部分内部函数
- [8d4af17](https://github.com/MetaCubeX/mihomo/commit/8d4af17585318e681f336c770ec0c32b83d3c12a) · 2026-12-30 · 优化 Tsubasa 中发送队列的实现
- [f96bde7](https://github.com/MetaCubeX/mihomo/commit/f96bde7c1386a00f415ae5d0422dbed51c24ad52) · 2026-12-30 · 优化 Tsubasa 中接收队列的实现
- [6d6c306](https://github.com/MetaCubeX/mihomo/commit/6d6c306d0447b7ea9bea30bb59fd8a327a8e7e34) · 2026-12-29 · 优化 Tsubasa 中发送和接收缓冲区的实现
- [13b484b](https://github.com/MetaCubeX/mihomo/commit/13b484b7afd74687bef75bd71caa6b384d6f90e8) · 2026-12-28 · 让关心内存使用的用户在使用 MIPS 栈的 WireGuard 出站时感到满意 (#3701)
- [1014944](https://github.com/MetaCubeX/mihomo/commit/1014944feda7d78a1fb37bac6ace5e79a443cfb2) · 2026-12-26 · 将 cpu/mlkem/hkdf/hpke/sha3 库更新为基于 go1.28 的版本
- [a7491bf](https://github.com/MetaCubeX/mihomo/commit/a7491bf17341540d83022c534184ff0a090a11a1) · 2026-12-26 · 减少因在写入数据后立即关闭而在 HTTP/3 中造成的数据丢失
- [5129748](https://github.com/MetaCubeX/mihomo/commit/5129748eb1acae736f0e8402e1d26eb557a47e0d) · 2026-12-26 · 提升 http 包中的 backgroundRead 与我们的 deadline.Conn 的兼容性。
- [9549255](https://github.com/MetaCubeX/mihomo/commit/95492550edb230dbaf3dc4bfe1ca87b51ede4f7a) · 2026-12-25 · 减少因在写入数据后立即关闭而在 HTTP/2 中造成的数据丢失
- [00d4ef6](https://github.com/MetaCubeX/mihomo/commit/00d4ef6daa1f13649d70388a64a327176383db17) · 2026-12-25 · 将 http 库更新为基于 go1.28 的版本
- [1271cb3](https://github.com/MetaCubeX/mihomo/commit/1271cb3275ff046adc160eff714bc05f92fd807d) · 2026-12-24 · 将 ssh-mldsa44-ed25519 复合算法添加到 ssh 出站
- [13e28f0](https://github.com/MetaCubeX/mihomo/commit/13e28f0813511428a5660f58b1e15a90e12565b4) · 2026-12-24 · 在 common httputils.CloseTransport 函数中适配新 API
- [2dd95af](https://github.com/MetaCubeX/mihomo/commit/2dd95af57cb729eda868f49bd519dff049011c93) · 2026-12-24 · 为 doh 共享通用的 httputils.CloseTransport 函数

---

## 中文翻译

新增内容由 **Index-Translate** 自动翻译，缓存于 [`translations.json`](translations.json)。

代码、版本号和链接会先换为占位符；配置键、命令名等标识符由提示规则要求原样保留。译文通过格式与占位符校验后才使用。

当前窗口内没有待译条目。
