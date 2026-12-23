# Mihomo Alpha 每周提交摘要（自动生成）

> 数据来源：[MetaCubeX/mihomo Alpha](https://github.com/MetaCubeX/mihomo/tree/Alpha)。
> 本页只汇总最近 7 天的 Alpha 提交，并自动生成中文翻译。
> Alpha 是开发分支，不代表已经进入稳定版。

## 本周概览

- 新功能：4 条
- 修复：7 条
- 维护：12 条

## 新功能

- [3324a28](https://github.com/MetaCubeX/mihomo/commit/3324a2899d8c9b897c61762b48b176c3232981de) · 2026-12-20 · 添加对朴素 UoT 的支持
- [60d4370](https://github.com/MetaCubeX/mihomo/commit/60d4370996a3dab54c1d737be6c04bafbcfb9e49) · 2026-12-20 · 添加对 Naive 入站的支持
- [4cd419e](https://github.com/MetaCubeX/mihomo/commit/4cd419e204b2a60b1ea28399983fce9403f42951) · 2026-12-20 · 添加对朴素出站的支持
- [148bb6b](https://github.com/MetaCubeX/mihomo/commit/148bb6b3c8cc473abf6fc7a5b42070ea4e6e9330) · 2026-12-16 · 添加对 sudoku v2 (tsudoku) 的支持 (#3643)

## 修复

- [9bc867b](https://github.com/MetaCubeX/mihomo/commit/9bc867be9b8f3b13cd2b9ed31a2f9fe1a5b8834c) · 2026-12-23 · h2mux 中请求和帧的未初始化填充
- [6a1b869](https://github.com/MetaCubeX/mihomo/commit/6a1b869edf27880daa367b3070c79b38dd636fff) · 2026-12-23 · UID/PROCESS-NAME 规则在 Linux 上遗漏了来自双栈套接字的 IPv4 流量 (#3497)
- [90a5d27](https://github.com/MetaCubeX/mihomo/commit/90a5d27ba8bba97c3d06f97dd5b9c46402abd5f6) · 2026-12-22 · 在旧版 ss 分享链接中解码填充的 base64 (#3649)
- [d46a8e8](https://github.com/MetaCubeX/mihomo/commit/d46a8e8b64a55df47bcf6a6d79f19f6402656031) · 2026-12-22 · 在整数范围解析时拒绝超出范围的值 (#3567)
- [9417623](https://github.com/MetaCubeX/mihomo/commit/9417623fbb0dde508c0edaacc2a982a6adde8ea0) · 2026-12-21 · 在数独测试中重试监听尝试
- [eaaec36](https://github.com/MetaCubeX/mihomo/commit/eaaec36e203f48ef55d004fe34ddfcbac33363f9) · 2026-12-20 · Naive 出站时发生数据丢失的问题
- [525d060](https://github.com/MetaCubeX/mihomo/commit/525d060ae9a13efe8f6c99ba9f6fd5100e259915) · 2026-12-20 · 解析无符号范围溢出问题

## 维护

- [6256b43](https://github.com/MetaCubeX/mihomo/commit/6256b432152f755f39b1dbecc2f7d79c14f7fa2d) · 2026-12-23 · 当 UoT 提供的字节切片小于实际大小时，会静默截断
- [44c4b9e](https://github.com/MetaCubeX/mihomo/commit/44c4b9e35d02501538ed7a8b29f9499829fc96eb) · 2026-12-23 · 调整用于 CI 的测试
- [929620b](https://github.com/MetaCubeX/mihomo/commit/929620bf42f3b29b3b281c0a218e0cc30ee5abdd) · 2026-12-23 · 在 Naive 出站中遵循发布路径
- [62ccbcf](https://github.com/MetaCubeX/mihomo/commit/62ccbcfdeb1bf3fb73129ddc62b9ada4c8781603) · 2026-12-23 · 更新 tfo-go 以适配 go1.28
- [1e82044](https://github.com/MetaCubeX/mihomo/commit/1e8204494fd9d32100c44924284b1976230dc730) · 2026-12-22 · 在 Naive 出站中使客户端生命周期和包处理与 Chromium 网络序列保持一致
- [81c2c5a](https://github.com/MetaCubeX/mihomo/commit/81c2c5a771c26fcfa57e81e0e29fec027a8ddb84) · 2026-12-21 · 在 Naive 出站中使代理套接字回调与 Chromium 网络序列保持一致
- [ea83ce8](https://github.com/MetaCubeX/mihomo/commit/ea83ce8b6381cb92ae2fa88e80e9538aa8feb8ed) · 2026-12-20 · 在 Naive 出站中减少客户端网络序列上的 QUIC 数据报传递
- [c329182](https://github.com/MetaCubeX/mihomo/commit/c3291827e511325c935424280f58760eed6182a1) · 2026-12-20 · 在 Naive 出站中按每个客户端的网络序列运行代理会话
- [0c5ac6c](https://github.com/MetaCubeX/mihomo/commit/0c5ac6c4811ace4f000442b7552aece99151dd47) · 2026-12-20 · 将一些影响 wazero 性能的提交向后移植
- [4a88f57](https://github.com/MetaCubeX/mihomo/commit/4a88f572fd34b3df9dab6a13e978cfd4899d6e5d) · 2026-12-16 · 移除未使用的代码
- [3b5380e](https://github.com/MetaCubeX/mihomo/commit/3b5380eaed1d5dd4d34fc1fdac0fe2b7b6d9842f) · 2026-12-16 · 支持在不为 sevenzip 分配每个文件头的情况下打开单个路径
- [d14c0b3](https://github.com/MetaCubeX/mihomo/commit/d14c0b3d67a8a42c044af1a86b0911ec4b910d5f) · 2026-12-16 · 避免构建和排序 7-Zip 的整个文件系统索引

---

## 中文翻译

新增内容由 **Index-Translate** 自动翻译，缓存于 [`translations.json`](translations.json)。

代码、版本号和链接会先换为占位符；配置键、命令名等标识符由提示规则要求原样保留。译文通过格式与占位符校验后才使用。

当前窗口内没有待译条目。
