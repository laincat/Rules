# Mihomo Alpha 每周提交摘要（自动生成）

> 数据来源：[MetaCubeX/mihomo Alpha](https://github.com/MetaCubeX/mihomo/tree/Alpha)。
> 本页只汇总最近 7 天的 Alpha 提交，并自动生成中文翻译。
> Alpha 是开发分支，不代表已经进入稳定版。

## 本周概览

- 新功能：6 条
- 修复：4 条
- 维护：10 条

## 新功能

- [3324a28](https://github.com/MetaCubeX/mihomo/commit/3324a2899d8c9b897c61762b48b176c3232981de) · 2026-12-20 · 添加对朴素 UoT 的支持
- [60d4370](https://github.com/MetaCubeX/mihomo/commit/60d4370996a3dab54c1d737be6c04bafbcfb9e49) · 2026-12-20 · 添加对 Naive 入站的支持
- [4cd419e](https://github.com/MetaCubeX/mihomo/commit/4cd419e204b2a60b1ea28399983fce9403f42951) · 2026-12-20 · 添加对朴素出站的支持
- [148bb6b](https://github.com/MetaCubeX/mihomo/commit/148bb6b3c8cc473abf6fc7a5b42070ea4e6e9330) · 2026-12-16 · 添加对 sudoku v2 (tsudoku) 的支持 (#3643)
- [fb87c1a](https://github.com/MetaCubeX/mihomo/commit/fb87c1a2a18944e2a54923baccc3f422736c08c5) · 2026-12-15 · 为官方二进制文件添加 `mihomo yq` 子命令
- [1c0a2ef](https://github.com/MetaCubeX/mihomo/commit/1c0a2ef626e17a302da65c671c8fe5dee793999f) · 2026-12-14 · 为 Tailscale 出站支持 `advertise-tags` (#3632)

## 修复

- [9417623](https://github.com/MetaCubeX/mihomo/commit/9417623fbb0dde508c0edaacc2a982a6adde8ea0) · 2026-12-21 · 在数独测试中重试监听尝试
- [eaaec36](https://github.com/MetaCubeX/mihomo/commit/eaaec36e203f48ef55d004fe34ddfcbac33363f9) · 2026-12-20 · Naive 出站时发生数据丢失的问题
- [525d060](https://github.com/MetaCubeX/mihomo/commit/525d060ae9a13efe8f6c99ba9f6fd5100e259915) · 2026-12-20 · 解析无符号范围溢出问题
- [89c812b](https://github.com/MetaCubeX/mihomo/commit/89c812ba31462574a34c9a7e6d1cfdf9ca9c9e1f) · 2026-12-15 · 在 macOS 上回退使用 KERN_PROCARGS2 获取进程路径 (#3630)

## 维护

- [81c2c5a](https://github.com/MetaCubeX/mihomo/commit/81c2c5a771c26fcfa57e81e0e29fec027a8ddb84) · 2026-12-21 · 在 Naive 出站中使代理套接字回调与 Chromium 网络序列保持一致
- [ea83ce8](https://github.com/MetaCubeX/mihomo/commit/ea83ce8b6381cb92ae2fa88e80e9538aa8feb8ed) · 2026-12-20 · 在 Naive 出站中减少客户端网络序列上的 QUIC 数据报传递
- [c329182](https://github.com/MetaCubeX/mihomo/commit/c3291827e511325c935424280f58760eed6182a1) · 2026-12-20 · 在 Naive 出站中按每个客户端的网络序列运行代理会话
- [0c5ac6c](https://github.com/MetaCubeX/mihomo/commit/0c5ac6c4811ace4f000442b7552aece99151dd47) · 2026-12-20 · 将一些影响 wazero 性能的提交向后移植
- [4a88f57](https://github.com/MetaCubeX/mihomo/commit/4a88f572fd34b3df9dab6a13e978cfd4899d6e5d) · 2026-12-16 · 移除未使用的代码
- [3b5380e](https://github.com/MetaCubeX/mihomo/commit/3b5380eaed1d5dd4d34fc1fdac0fe2b7b6d9842f) · 2026-12-16 · 支持在不为 sevenzip 分配每个文件头的情况下打开单个路径
- [d14c0b3](https://github.com/MetaCubeX/mihomo/commit/d14c0b3d67a8a42c044af1a86b0911ec4b910d5f) · 2026-12-16 · 避免构建和排序 7-Zip 的整个文件系统索引
- [92395ca](https://github.com/MetaCubeX/mihomo/commit/92395ca6da4ead7f133416479b3dd70b232698b7) · 2026-12-15 · 更新 lz4
- [57233cc](https://github.com/MetaCubeX/mihomo/commit/57233cc1fcbe27d0ac0f06c3c57fc9c454818fc2) · 2026-12-14 · 为 RESTful API 的组延迟测试添加支持，以保留固定选择 (#3626)
- [1ca3a68](https://github.com/MetaCubeX/mihomo/commit/1ca3a6883318af3d95b34a1ef2c1b63970a56bac) · 2026-12-14 · 更新 mieru 版本 (#3638)

---

## 中文翻译

新增内容由 **Index-Translate** 自动翻译，缓存于 [`translations.json`](translations.json)。

代码、版本号和链接会先换为占位符；配置键、命令名等标识符由提示规则要求原样保留。译文通过格式与占位符校验后才使用。

当前窗口内没有待译条目。
