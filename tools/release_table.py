"""Render the subscription index using the published asset timestamps (UTC)."""
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

LABELS = {
    'AI': 'AI 服务域名', 'AI.Extra': 'AI 服务补充规则', 'Ozon': 'Ozon 电商域名',
    'Ozon.Extra': 'Ozon 关键词与 IP', 'Comics': '漫画站分流', 'Custom': '自定义分流',
    'Japan': '日本站点分流', 'Special': '手动优先分流',
    'Advertising.Reject': '广告域名主库', 'Advertising.RejectExtra': '广告域名补充库',
    'Advertising.Drop': '遥测请求丢弃', 'Advertising.NonIP': '广告关键词与非 IP 规则',
    'Advertising.NoDrop': '广告请求拒绝（保留连接）', 'Advertising.IP': '广告 IP 与 ASN',
}
MODULES = {
    'Advertising': '通用去广告模块', 'Bilibili.Compatibility': '哔哩哔哩兼容模块',
    'HongGuo': '红果去广告', 'HongGuo.Diagnostic': '红果广告与直播诊断',
    'CaiYunX': '彩云天气模块', 'Downloads-Rules': '下载与 P2P 分流',
    'Game-Rules': '游戏分流', 'LocalDev': '本机开发回环', 'Mitm_All': 'HTTPS 解密主机配置',
    'Ozon': 'Ozon 分流模块', 'Ponte': 'Ponte 家庭网络', 'SSID-Setting': '按 Wi-Fi 切换 DNS',
    'Telegram': 'Telegram 分流',
}


def count_rules(path):
    if path.suffix == '.mrs':
        try:
            from compression import zstd
        except ImportError:  # GitHub's Ubuntu runner provides the zstd CLI.
            data = subprocess.check_output(['zstd', '-dc', str(path)])[:13]
        else:
            with zstd.open(path, 'rb') as stream:
                data = stream.read(13)
        if len(data) != 13 or data[:4] != b'MRS\x01':
            raise ValueError(f'Invalid MRS header: {path}')
        return int.from_bytes(data[5:13], 'big')
    section = ''
    count = 0
    for raw in path.read_text(encoding='utf-8-sig').splitlines():
        line = raw.strip()
        if not line or line.startswith(('#', ';', '//')):
            continue
        if path.suffix == '.yaml':
            count += line.startswith('- ')
        elif path.suffix == '.sgmodule':
            if line.startswith('[') and line.endswith(']'):
                section = line.lower()
            elif section == '[rule]':
                count += 1
        else:
            count += 1
    return count if path.suffix != '.sgmodule' or count else None


def render(repository, assets, paths):
    dates = {item['name']: item['updated_at'][:10] for item in assets}
    groups = {}
    def add(label, name, count, platform):
        link = f'[{platform}](https://github.com/{repository}/releases/latest/download/{quote(name)})'
        groups.setdefault((label, dates[name], count), []).append(link)

    for path in paths:
        if path.suffix not in ('.mrs', '.list', '.yaml', '.sgmodule'):
            continue
        labels = MODULES if path.suffix == '.sgmodule' else LABELS
        add(labels.get(path.stem, path.stem), path.name, count_rules(path), path.parts[0])
    for name, label in [('rulesets.tar.gz', '全部规则集'), ('modules.tar.gz', 'Surge 功能模块整包')]:
        add(label, name, None, '整包下载')
    rows = ['| 功能 | 下载链接 | 更新日期（UTC） | 规则数量 |', '|---|---|---|---:|']
    for (label, date, count), links in groups.items():
        rows.append(f"| {label} | {' · '.join(links)} | {date} | {count if count is not None else '—'} |")
    return '\n'.join(rows)


if __name__ == '__main__':
    metadata = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
    print(render(sys.argv[1], metadata['assets'], [Path(p) for p in sys.argv[3:]]))
