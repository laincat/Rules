"""Resolve local repository links with exact case, including on Windows."""
import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
LINK = re.compile(r'\]\(([^)\s]+)\)|(?:href|src)="([^"]+)"')


def anchors(text):
    result = set(re.findall(r'<a (?:id|name)="([^"]+)"', text))
    for title in re.findall(r'^#{1,6} (.+)$', text, re.M):
        title = re.sub(r'\[([^]]+)\]\([^)]+\)', r'\1', title)
        result.add(re.sub(r'[^\w -]', '', title.lower()).replace(' ', '-'))
    return result


class DocsLinks(unittest.TestCase):
    def test_relative_links_and_anchors(self):
        for page in ROOT.rglob('*.md'):
            if any(part.startswith('.') for part in page.relative_to(ROOT).parts):
                continue
            text = re.sub(r'^```.*?^```', '', page.read_text(encoding='utf-8'), flags=re.M | re.S)
            for markdown, html in LINK.findall(text):
                url = urlsplit(markdown or html)
                if url.scheme or url.netloc:
                    continue
                with self.subTest(page=page.relative_to(ROOT), target=url.geturl()):
                    target = page.parent if url.path else page
                    for part in Path(unquote(url.path)).parts:
                        if part == '..':
                            target = target.parent
                            self.assertTrue(target.is_relative_to(ROOT))
                        else:
                            self.assertIn(part, {p.name for p in target.iterdir()})
                            target /= part
                    if url.fragment and target.suffix == '.md':
                        self.assertIn(unquote(url.fragment), anchors(target.read_text(encoding='utf-8')))
