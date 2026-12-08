"""Offline HongGuo model checks; not Surge-engine, merged-profile or device tests."""
from collections import deque
from pathlib import Path
import fnmatch
import itertools
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]
MODULES = ROOT / "Surge/Advertising"
SCRIPT_VERSION = "2026.12.08.1"
EXPECTED = {
    # 正片 / 图片 / API 例外
    "v3-reading-video.qznovelvod.com": "DIRECT",
    "v3-reading-videocdn.qznovelvod.com": "DIRECT",
    "v1-reading-video-reading-ad.qznovelvod.com": "DIRECT",
    "n98-v-readingvideo.qznovelvod.com": "DIRECT",
    "v6-normal.qznovelvod.com": "DIRECT",
    "qznovelvod.com": "DIRECT",
    "voice-fq-tts.fqnovelvod.com": "DIRECT",
    "fqnovelvod.com": "DIRECT",
    "p3-ad-sign.byteimg.com": "DIRECT",
    "p3-tt.byteimg.com": "DIRECT",
    "p6-novel.byteimg.com": "DIRECT",
    "p6-novel-sign.byteimg.com": "DIRECT",
    "api5-normal.fqnovel.com": "DIRECT",
    "api3-normal-lq.fqnovel.com": "DIRECT",
    "api5-normal-sinfonlinea.fqnovel.com": None,
    # 广告视频 / 广告素材
    "v5-ex-reading-ad.qznovelvod.com": "REJECT",
    "v6-reading-ad.qznovelvod.com": "REJECT",
    "v6-bd-daily-reading-ad.qznovelvod.com": "REJECT",
    "v6-se-daily-reading-ad.qznovelvod.com": "REJECT",
    "v6-se-sjy-daily-reading-ad.qznovelvod.com": "REJECT",
    "p6-ad-sign.byteimg.com": "REJECT",
    "p6-mgsdk-sign.byteimg.com": "REJECT",
    "p6-luckycat-misc.byteimg.com": "REJECT",
    # 穿山甲与联盟广告
    "ads5-normal.zijieapi.com": "REJECT",
    "ads3-normal-lq.zijieapi.com": "REJECT",
    "ads3-normal-lf.zijieapi.com": "REJECT",
    "ads-normal-other.zijieapi.com": "REJECT",
    "ads3-normality.zijieapi.com": None,
    "api-access.pangolin-sdk-toutiao2.com": "REJECT",
    "log-api.pangolin-sdk-toutiao-extra.com": "REJECT",
    "pangolin-sdk-toutiao2.com": "REJECT",
    "business.pangolin-sdk-toutiao2.com": "REJECT",
    "ad.pangolin.cn": "REJECT",
    # 红果自身广告域与广告调度
    "hongguoapp.com": "REJECT",
    "hk.hongguosdk.com": "REJECT",
    "hongguo.ad": "REJECT",
    "hongguoduanju.com": "DIRECT",
    "tnc.snssdk.com": "REJECT",
    "tnc3-alisc1.zijieapi.com": "REJECT",
    # 弹窗 / 落地页 / 伪广告 CDN
    "praisewindow-sinfonlinea.ugsdk.cn": "REJECT",
    "praisewindow.ugsdk.cn": "REJECT",
    "praisewindow-other.ugsdk.cn": None,
    "activity-ag.awemeughun.com": "REJECT",
    "sf3-ttcdn-tos.pstatp.com": "REJECT",
    "comfylink.com": "REJECT",
    "ad.toutiao.com": "REJECT",
    # 埋点
    "mon.toutiaocloud.net": "REJECT",
    "mon.zijieapi.com": "REJECT",
    "applog.zijieapi.com": "REJECT",
    "log3-applog.fqnovel.com": "REJECT",
    "rtlog3-applog.fqnovel.com": "REJECT",
    "rtlog5-applog-lq.fqnovel.com": "REJECT",
    "mon3-misc.fqnovel.com": "REJECT",
    "reading-tracking.fqnovel.com": None,
    "isaas.ecombdapi.com": None,
    "dig.bdurl.net": "REJECT",
    # 有意不拦：共用域与直播域，避免影响其他字节应用
    "webcast.amemv.com": None,
    "webcast-open.douyin.com": None,
    "douyinvod.com": None,
    "byteimg.com": None,
    "zijieapi.com": None,
    "amemv.com": None,
    "api5-normal.zijieapi.com": None,
    "example.com": None,
}


def sections(text):
    result = {}
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", ";", "//")):
            continue
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1]
            if current in result:
                raise ValueError("duplicate section: " + current)
            result[current] = []
        elif current is None:
            raise ValueError("entry outside a section")
        else:
            result[current].append(line)
    return result


def rules(text):
    result = []
    for line in sections(text)["Rule"]:
        kind, pattern, policy_name = line.split(",")
        if kind not in {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-WILDCARD", "DOMAIN-KEYWORD"}:
            raise ValueError("unsupported model rule: " + kind)
        result.append((kind, pattern, policy_name))
    return result


def matches(rule, host):
    kind, pattern, _ = rule
    host = host.lower().removesuffix(".")
    if kind == "DOMAIN":
        return host == pattern
    if kind == "DOMAIN-SUFFIX":
        return host == pattern or host.endswith("." + pattern)
    if kind == "DOMAIN-KEYWORD":
        return pattern in host
    return fnmatch.fnmatchcase(host, pattern)


def policy(rule_list, host):
    return next((r[2] for r in rule_list if matches(r, host)), None)


def globs(rule):
    kind, pattern, _ = rule
    return (pattern, "*." + pattern) if kind == "DOMAIN-SUFFIX" else (pattern,)


def closure(patterns, states):
    result = set(states)
    work = list(states)
    while work:
        branch, index = work.pop()
        if index < len(patterns[branch]) and patterns[branch][index] == "*":
            next_state = (branch, index + 1)
            if next_state not in result:
                result.add(next_state)
                work.append(next_state)
    return frozenset(result)


def advance(patterns, states, char):
    out = set()
    for branch, index in states:
        pattern = patterns[branch]
        if index < len(pattern):
            if pattern[index] == "*":
                out.add((branch, index))
            elif pattern[index] == char:
                out.add((branch, index + 1))
    return closure(patterns, out)


def accepts(patterns, states):
    return any(index == len(patterns[branch]) for branch, index in states)


def inclusion(narrow, wide):
    """Finite-state proof for literal/* patterns, including dots matched by *."""
    literal_chars = set("".join(narrow + wide)) - {"*"}
    if literal_chars & set("?[]#"):
        raise ValueError("proof supports only literal/* patterns")
    # Every nonliteral character is equivalent to the fresh representative '#'.
    alphabet = sorted(literal_chars | {"#"})
    start = tuple(closure(p, [(i, 0) for i in range(len(p))]) for p in (narrow, wide))
    work = deque([start])
    seen = {start}
    while work:
        a, b = work.popleft()
        if accepts(narrow, a) and not accepts(wide, b):
            return False
        for char in alphabet:
            na = advance(narrow, a, char)
            if not na:
                continue
            state = (na, advance(wide, b, char))
            if state not in seen:
                seen.add(state)
                work.append(state)
    return True


def hosts_for(rule):
    kind, pattern, _ = rule
    if kind == "DOMAIN":
        return [pattern, "x." + pattern, pattern + ".other.example"]
    if kind == "DOMAIN-SUFFIX":
        return [pattern, "x." + pattern, "a.b." + pattern, pattern + ".other.example", "evil" + pattern]
    if kind == "DOMAIN-KEYWORD":
        return [pattern, "x." + pattern, pattern + ".example", "x" + pattern + "y.example"]
    pieces = pattern.split("*")
    words = ["", "0", "3", "5", "12", "x", "-lq", "-lf", "x.y",
             "-reading-video", "-reading-videocdn", "-se-sjy-daily"]
    out = []
    for replacements in itertools.product(words, repeat=len(pieces) - 1):
        value = pieces[0] + "".join(a + b for a, b in zip(replacements, pieces[1:]))
        if all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
               for label in value.split(".")):
            out.extend([value, value.upper(), value + ".", value + ".other.example"])
    return out


class HongGuoModuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main_text = (MODULES / "HongGuo.sgmodule").read_text(encoding="utf-8")
        cls.main = rules(cls.main_text)

    def test_rule_inventory_is_flat_and_unique(self):
        self.assertEqual(len(self.main), 86)
        self.assertEqual(len({(k, p) for k, p, _ in self.main}), len(self.main))
        for kind, pattern, name in self.main:
            with self.subTest(rule=(kind, pattern)):
                self.assertIn(name, {"DIRECT", "REJECT"})
                self.assertFalse(pattern.startswith(".") or pattern.endswith("."), pattern)
                if kind == "DOMAIN":
                    self.assertNotIn("*", pattern)
        self.assertEqual(sum(1 for r in self.main if r[2] == "DIRECT"), 13)

    def test_policy_regressions(self):
        for host, expected in EXPECTED.items():
            with self.subTest(host=host):
                self.assertEqual(policy(self.main, host), expected)
        self.assertGreater(len(EXPECTED), 60)

    def test_ad_video_and_exception_ordering(self):
        order = {(k, p): i for i, (k, p, _) in enumerate(self.main)}
        cdn = order[("DOMAIN-SUFFIX", "qznovelvod.com")]
        for rule in self.main:
            if rule[1].endswith(".qznovelvod.com") and rule[2] == "REJECT":
                self.assertLess(order[(rule[0], rule[1])], cdn, rule[1])
        novel_sign = order[("DOMAIN-WILDCARD", "*-novel-sign.byteimg.com")]
        for rule in self.main:
            if rule[1].endswith("ad-sign.byteimg.com") and rule[2] == "REJECT":
                self.assertLess(novel_sign, order[(rule[0], rule[1])], rule[1])

    def test_no_broad_shared_domain_rules(self):
        for host in ("byteimg.com", "fqnovelpic.com", "douyinvod.com", "douyinpic.com",
                     "douyinstatic.com", "bytegecko.com", "amemv.com", "webcast-open.douyin.com"):
            with self.subTest(host=host):
                self.assertIsNone(policy(self.main, host))

    def test_inclusion_proof_rejects_counterexamples(self):
        self.assertTrue(inclusion(("a*",), ("*",)))
        self.assertFalse(inclusion(("*",), ("a*",)))
        self.assertFalse(inclusion(("p3-ad-sign.byteimg.com",), ("p6-ad-sign.byteimg.com",)))
        with self.assertRaises(ValueError):
            inclusion(("a?",), ("*",))

    def test_generated_hosts_model_is_consistent(self):
        hosts = set(EXPECTED)
        for rule in self.main:
            hosts.update(hosts_for(rule))
        self.assertGreater(len(hosts), 3000)
        for host in sorted(hosts):
            value = policy(self.main, host)
            self.assertIn(value, (None, "DIRECT", "REJECT"), host)
            if value is not None:
                self.assertEqual(policy(self.main, host.upper()), value, host)

    def test_diagnostic_is_standalone_and_mitm_is_narrow_and_appended(self):
        text = (MODULES / "HongGuo.Diagnostic.sgmodule").read_text(encoding="utf-8")
        main, diagnostic = sections(self.main_text), sections(text)
        self.assertEqual(set(main), {"Rule"})
        self.assertEqual(set(diagnostic), {"Rule", "Script", "MITM"})
        exception = r"URL-REGEX,^https://is\.snssdk\.com/service/settings/v3/(?:\?[^#]*)?$,DIRECT"
        original = main["Rule"].copy()
        original.insert(original.index("DOMAIN,is.snssdk.com,REJECT"), exception)
        idx = original.index("DOMAIN-SUFFIX,hongguoapp.com,REJECT")
        original[idx:idx] = ["DOMAIN-SUFFIX,hongguoapp.com,DIRECT", "DOMAIN-SUFFIX,hongguosdk.com,DIRECT"]
        self.assertEqual(diagnostic["Rule"], original)
        for content in (self.main_text, text):
            for field in ("name", "desc", "homepage"):
                self.assertRegex(content, rf"(?m)^#!{field}\s*=\s*\S")
        self.assertIn("无需 MITM", self.main_text)
        self.assertEqual(len(diagnostic["MITM"]), 1)
        key, value = map(str.strip, diagnostic["MITM"][0].split("=", 1))
        self.assertEqual(key, "hostname")
        self.assertTrue(value.startswith("%APPEND% "))
        hosts = [h.strip() for h in value.removeprefix("%APPEND%").split(",")]
        expected_hosts = {f"api{n}-normal{suffix}.fqnovel.com" for n in (3, 5) for suffix in ("", "-lq")}
        expected_hosts.update({"api5-normal-sinfonlinea.fqnovel.com", "is.snssdk.com", "ib.snssdk.com"})
        expected_hosts |= {"ad.zijieapi.com", "ads.zijieapi.com", "ads3-normal.zijieapi.com", "ads5-normal.zijieapi.com"}
        expected_hosts |= {f"ads{n}-normal-{region}.zijieapi.com" for n in (3, 5) for region in ("lf", "hl", "lq")}
        expected_hosts |= {"webcast.amemv.com", "webcast-open.amemv.com", "webcast-open.douyin.com", "webcast5-open-lf.douyin.com", "search.amemv.com"}
        expected_hosts |= {"webcast100-ws-open.douyin.com", "webcast100-ws-c.amemv.com"}
        expected_hosts |= {"lf-webcast-gr-sourcecdn.bytegecko.com", "lf-webcast-sourcecdn-tos.bytegecko.com"}
        expected_hosts |= {f"lf{n}-webcastcdn-tos.douyinstatic.com" for n in (1, 3, 6, 9)}
        expected_hosts |= {"hongguoduanju.com", "hongguoapp.com", "hongguosdk.com"}
        self.assertEqual(len(hosts), 33)
        self.assertEqual(set(hosts), expected_hosts)
        self.assertEqual(len(diagnostic["Script"]), 3)
        scripts = {}
        for line in diagnostic["Script"]:
            parts = [tuple(map(str.strip, part.split("=", 1))) for part in line.split("=", 1)[1].split(",")]
            settings = dict(parts)
            self.assertEqual(len(settings), len(parts))
            self.assertEqual(settings["timeout"], "2")
            self.assertEqual(settings["script-path"], "https://raw.githubusercontent.com/laincat/Rules/main/Surge/Advertising/" + ("HongGuo.Diagnostic.Report.js" if settings["type"] == "generic" else "HongGuo.Diagnostic.js") + "?v=" + SCRIPT_VERSION)
            scripts[settings["type"]] = settings
        self.assertEqual(set(scripts), {"http-request", "http-response", "generic"})
        self.assertEqual(scripts["http-request"]["requires-body"], "false")
        self.assertNotIn("max-size", scripts["http-request"])
        self.assertEqual(scripts["http-response"]["requires-body"], "true")
        self.assertEqual(scripts["http-response"]["max-size"], "262144")
        request, response = [re.compile(scripts[k]["pattern"]) for k in ("http-request", "http-response")]
        for host in expected_hosts:
            self.assertEqual(bool(request.search("https://" + host + "/unknown?private=synthetic")), host not in {"is.snssdk.com", "ib.snssdk.com"})
            self.assertIsNone(request.search("https://" + host + ".evil.example/"))
            self.assertIsNone(response.search("https://" + host + "/webcast/im/fetch/"))
        for url in ("https://webcast5-open-lf.douyin.com/webcast/room/enter/", "https://webcast.amemv.com/webcast/feed/", "https://ad.zijieapi.com/api/ad/v1/",
                    "https://api5-normal.fqnovel.com/novel/player/video_detail/v1/",
                    "https://search.amemv.com/aweme/v1/live/search/"):
            self.assertIsNotNone(response.search(url))
        for url in ("http://webcast.amemv.com/webcast/feed/", "https://user:pass@webcast.amemv.com/webcast/feed/",
                    "https://webcast.amemv.com/webcast/feed/extra", "https://webcast.amemv.com/webcast/im/fetch/",
                    "wss://webcast100-ws-open.douyin.com/webcast/im/push/v3/",
                    "https://lf3-webcastcdn-tos.douyinstatic.com/asset.js"):
            self.assertIsNone(response.search(url))

    def test_javascript_synthetic_cases(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node.js is required for diagnostic script regression tests")
        result = subprocess.run(
            [node, str(Path(__file__).with_name("hongguo_diagnostic.test.cjs"))],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
