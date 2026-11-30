# Mihomo Alpha 每周提交摘要（自动生成）

> 数据来源：[MetaCubeX/mihomo Alpha](https://github.com/MetaCubeX/mihomo/tree/Alpha)。
> 本页只汇总最近 7 天的 Alpha 提交，并自动生成中文翻译。
> Alpha 是开发分支，不代表已经进入稳定版。

## 本周概览

- 新功能：2 条
- 修复：8 条
- 维护：1 条

## 新功能

- [7221485](https://github.com/MetaCubeX/mihomo/commit/72214858cf424211fbdae67dd75030609d4603dc) · 2026-11-29 · 允许配置 XHTTP 的 HTTP/2 流接收窗口 (#3331)
- [c7af25c](https://github.com/MetaCubeX/mihomo/commit/c7af25cee0ef8f93b6922d9de4ba1b233ea0089c) · 2026-11-24 · 为 GOST 中继添加 WebSocket 支持 (#3507)

## 修复

- [faf5a5e](https://github.com/MetaCubeX/mihomo/commit/faf5a5e0a2d72a31bac4de4f50e4f2250312fd23) · 2026-11-30 · sniffer 的 skipList 中不再缓存零字节已关闭的连接 (#3550)
- [5807ee0](https://github.com/MetaCubeX/mihomo/commit/5807ee08fd27a35b73eb38957953fd83ed75abcd) · 2026-11-29 · ResetConnection 时忘记取消正在进行的 DNS 查找 (#3533)
- [4ffa6ee](https://github.com/MetaCubeX/mihomo/commit/4ffa6eea4bcb49a4d9a08898bbded0dab703ee3b) · 2026-11-29 · 在写入 101 之前验证 WebSocket 升级和 Hijacker (#3538)
- [ba0cfd0](https://github.com/MetaCubeX/mihomo/commit/ba0cfd094e1574c48113fb5c79a613fafe788014) · 2026-11-29 · 当 FragCount 不匹配时重置 hysteria 碎片整理程序 (#3537)
- [87e0848](https://github.com/MetaCubeX/mihomo/commit/87e08489b701e919730594b0fa5300d2a9d1dc84) · 2026-11-27 · 在 Tailscale SystemPacketListener 中传递有效的 rAddrPort (#3535)
- [53f61d4](https://github.com/MetaCubeX/mihomo/commit/53f61d42915be657600ef6b81611d0012e816ffe) · 2026-11-25 · 当系统时钟错误时，避免 xhttp 初始化恐慌 (#3521)
- [dd74780](https://github.com/MetaCubeX/mihomo/commit/dd74780d4e1cea475b450715268d7c38d28dd014) · 2026-11-25 · 当 smux 选项无效时，关闭出站连接 (#3517)
- [fc3bd70](https://github.com/MetaCubeX/mihomo/commit/fc3bd70369129c2f28d9c8a248c1969d06f8983c) · 2026-11-24 · 始终将域名转换为小写以进行规则匹配

## 维护

- [e13f0f1](https://github.com/MetaCubeX/mihomo/commit/e13f0f187e0cea409b9cfc5a2373d6c87a57082c) · 2026-11-24 · 更新 mieru 版本 (#3514)

---

## 中文翻译

新增内容由 **Index-Translate** 自动翻译，缓存于 [`translations.json`](translations.json)。

代码、版本号和链接会先换为占位符；配置键、命令名等标识符由提示规则要求原样保留。译文通过格式与占位符校验后才使用。

当前窗口内没有待译条目。
