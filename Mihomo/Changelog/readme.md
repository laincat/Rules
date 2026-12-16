# Mihomo Alpha 每周提交摘要（自动生成）

> 数据来源：[MetaCubeX/mihomo Alpha](https://github.com/MetaCubeX/mihomo/tree/Alpha)。
> 本页只汇总最近 7 天的 Alpha 提交，并自动生成中文翻译。
> Alpha 是开发分支，不代表已经进入稳定版。

## 本周概览

- 新功能：3 条
- 修复：6 条
- 维护：7 条

## 新功能

- [148bb6b](https://github.com/MetaCubeX/mihomo/commit/148bb6b3c8cc473abf6fc7a5b42070ea4e6e9330) · 2026-12-16 · 添加对 sudoku v2 (tsudoku) 的支持 (#3643)
- [fb87c1a](https://github.com/MetaCubeX/mihomo/commit/fb87c1a2a18944e2a54923baccc3f422736c08c5) · 2026-12-15 · 为官方二进制文件添加 `mihomo yq` 子命令
- [1c0a2ef](https://github.com/MetaCubeX/mihomo/commit/1c0a2ef626e17a302da65c671c8fe5dee793999f) · 2026-12-14 · 为 Tailscale 出站支持 `advertise-tags` (#3632)

## 修复

- [89c812b](https://github.com/MetaCubeX/mihomo/commit/89c812ba31462574a34c9a7e6d1cfdf9ca9c9e1f) · 2026-12-15 · 在 macOS 上回退使用 KERN_PROCARGS2 获取进程路径 (#3630)
- [af0c8cd](https://github.com/MetaCubeX/mihomo/commit/af0c8cd6fe314e01cad8bb6bfbe3df717262a1a0) · 2026-12-11 · 避免源端口冲突时出现 DIRECT UDP 自循环 (#3616)
- [4b229ff](https://github.com/MetaCubeX/mihomo/commit/4b229ff6e97a180873d79e0116fd33fca49a71a1) · 2026-12-11 · 转换器保留了带端口跳变的 IPv6 Hysteria2 链接 (#3610)
- [8fd7667](https://github.com/MetaCubeX/mihomo/commit/8fd76679dd21d0261999f1b9d27e82558fbd0591) · 2026-12-10 · 在转换器中解码 Hysteria2 URI 的用户信息 (#3575)
- [ffe2bda](https://github.com/MetaCubeX/mihomo/commit/ffe2bda3ee81977be56b629954460467aad96512) · 2026-12-10 · tun 中的一些 IPv6 问题
- [cb80739](https://github.com/MetaCubeX/mihomo/commit/cb8073921dacf1d94f0e545cc7bfd2d2ef8e49a3) · 2026-12-10 · 在读取截止时间内保持 snell 入站记录的同步 (#3597)

## 维护

- [3b5380e](https://github.com/MetaCubeX/mihomo/commit/3b5380eaed1d5dd4d34fc1fdac0fe2b7b6d9842f) · 2026-12-16 · 支持在不为 sevenzip 分配每个文件头的情况下打开单个路径
- [d14c0b3](https://github.com/MetaCubeX/mihomo/commit/d14c0b3d67a8a42c044af1a86b0911ec4b910d5f) · 2026-12-16 · 避免构建和排序 7-Zip 的整个文件系统索引
- [92395ca](https://github.com/MetaCubeX/mihomo/commit/92395ca6da4ead7f133416479b3dd70b232698b7) · 2026-12-15 · 更新 lz4
- [57233cc](https://github.com/MetaCubeX/mihomo/commit/57233cc1fcbe27d0ac0f06c3c57fc9c454818fc2) · 2026-12-14 · 为 RESTful API 的组延迟测试添加支持，以保留固定选择 (#3626)
- [1ca3a68](https://github.com/MetaCubeX/mihomo/commit/1ca3a6883318af3d95b34a1ef2c1b63970a56bac) · 2026-12-14 · 更新 mieru 版本 (#3638)
- [39a03b8](https://github.com/MetaCubeX/mihomo/commit/39a03b84f98efb5e3ea22698eb0226ac391b5866) · 2026-12-11 · 如果 WSS 使用了 ECH，则不要修改外层的 ALPN
- [a2a717c](https://github.com/MetaCubeX/mihomo/commit/a2a717c49a0dc1961fad26b444633ba07b7ba094) · 2026-12-11 · 在 Android 上启用 wasm 编译器引擎

---

## 中文翻译

新增内容由 **Index-Translate** 自动翻译，缓存于 [`translations.json`](translations.json)。

代码、版本号和链接会先换为占位符；配置键、命令名等标识符由提示规则要求原样保留。译文通过格式与占位符校验后才使用。

当前窗口内没有待译条目。
