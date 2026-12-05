"""An isotope address written in prose is a `web+isotope:` URL.

The token is derived by the canon and stays `iso-<atom>-v<n>:<16 hex>`; the URL
is the written form. le.ad composes the two schemes: a `web+desk:` URL opens a
desk, and the desk resolves the `web+isotope:` URL it carries.

The scan covers skill and doc markdown. Machine fields (`atoms.json`,
`fragment.json`, a manifest's `isotope`) keep the bare token — they are the
address, not a link.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]

TOKEN = re.compile(r"^iso-[a-z0-9]+(?:-[a-z0-9]+)*-v[0-9]+:[0-9a-f]{16}(?:@[0-9]+)?$")
URL = re.compile(r"web\+isotope:[^\s`)\]>]+")
BARE = re.compile(r"`(iso-[a-z0-9]+(?:-[a-z0-9]+)*-v[0-9]+:[0-9a-f]{16}(?:@[0-9]+)?)`")
SCAN = ("skills", "docs", "fragments")


def check_url(url):
    parts = urlsplit(url)
    if parts.scheme != "web+isotope" or parts.netloc:
        return False
    return bool(TOKEN.match(parts.path))


TEMPLATE = ("<atom", "<16 hex")


def _lines(base):
    for path in sorted(base.rglob("*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            if any(marker in line for marker in TEMPLATE):
                continue  # a shape like web+isotope:iso-<atom>-v<n>:<16 hex>
            yield path, line


def written_urls(root):
    found = []
    for name in SCAN:
        base = Path(root) / name
        if not base.is_dir():
            continue
        for path, line in _lines(base):
            for match in URL.finditer(line):
                found.append((path.relative_to(root).as_posix(), match.group(0)))
    return found


def bare_tokens(root):
    found = []
    for name in SCAN:
        base = Path(root) / name
        if not base.is_dir():
            continue
        for path, line in _lines(base):
            for match in BARE.finditer(line):
                found.append((path.relative_to(root).as_posix(), match.group(1)))
    return found


class IsotopeURLTest(unittest.TestCase):
    def test_accepts_the_url_form(self):
        self.assertTrue(check_url("web+isotope:iso-bundle-inspect-v1:48d10094385353b4"))

    def test_accepts_a_pinned_address(self):
        self.assertTrue(check_url("web+isotope:iso-open-ticket-v1:55fa820764e95b48@42"))

    def test_rejects_a_bare_token(self):
        self.assertFalse(check_url("iso-bundle-inspect-v1:48d10094385353b4"))

    def test_rejects_a_wrong_scheme(self):
        self.assertFalse(check_url("https://iso-bundle-inspect-v1:48d10094385353b4"))

    def test_rejects_a_truncated_token(self):
        self.assertFalse(check_url("web+isotope:iso-bundle-inspect-v1:48d1"))

    def test_every_written_url_is_valid(self):
        self.assertEqual([item for item in written_urls(ROOT)
                          if not check_url(item[1])], [])

    def test_no_bare_token_is_written_as_an_address(self):
        self.assertEqual(bare_tokens(ROOT), [])


if __name__ == "__main__":
    unittest.main()
