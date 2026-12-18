"""Guard format and behavior of the shipped rule-provider configuration."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


class ProviderTests(unittest.TestCase):
    def test_alidns_doq_uses_the_standard_port_alongside_both_doh_servers(self):
        config = (ROOT / 'Mihomo/config.yaml').read_text(encoding='utf-8')
        servers = json.loads(re.search(r'^  nameserver: (\[.*\])$', config, re.M)[1])
        self.assertEqual(servers, ['https://doh.pub/dns-query', 'https://dns.alidns.com/dns-query',
                                   'quic://dns.alidns.com:853'])

    def test_provider_formats_match_their_sources(self):
        config = (ROOT / 'Mihomo/config.yaml').read_text(encoding='utf-8')
        formats = dict(re.findall(r'&(\w+) \{[^\n}]*format: (\w+)', config))
        providers = re.findall(
            r'^  ([\w-]+): \{ <<: \*(\w+), behavior: (\w+), url: "([^"]+)"', config, re.M)
        routes = re.findall(r'^  - RULE-SET,([^,]+),', config, re.M)
        self.assertTrue(routes)
        self.assertCountEqual(routes, [name for name, *_ in providers])
        for name, anchor, behavior, url in providers:
            with self.subTest(provider=name):
                if url.startswith('https://ruleset.skk.moe/Clash/'):
                    self.assertTrue(url.endswith('.txt'))
                    self.assertEqual(formats[anchor], 'text')
                    self.assertEqual(behavior, 'domain' if '/domainset/' in url else 'classical')
                elif url.endswith('.mrs'):
                    self.assertEqual((formats[anchor], behavior), ('mrs', 'domain'))
                else:
                    self.assertEqual((formats[anchor], behavior), ('yaml', 'classical'))
                if '/laincat/Rules/' in url:
                    self.assertEqual(len(list((ROOT / 'Mihomo').glob('*/' + url.split('/')[-1]))), 1)
