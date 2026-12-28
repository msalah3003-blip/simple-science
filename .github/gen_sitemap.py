#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild sitemap.xml from the pages on disk.

26 Dec (main): sitemap-coverage failed on 15-16 pages that existed on disk but were absent from
sitemap.xml - new pages landed and nothing added them. This keeps the sitemap derived from the
files, using the same exclusions the coverage job uses, so the two cannot drift apart.

  python3 .github/gen_sitemap.py            # writes sitemap.xml
  python3 .github/gen_sitemap.py --check    # exit 1 if it would change
"""
import datetime
import fnmatch
import os
import re
import sys

BASE = 'https://msalah3003-blip.github.io/simple-science/'
OUT = 'sitemap.xml'
SKIP_FILE = '.github/sitemap-skip.txt'


def skip_patterns():
    pats = []
    if os.path.exists(SKIP_FILE):
        for line in open(SKIP_FILE, encoding='utf-8'):
            line = line.strip()
            if line and not line.startswith('#'):
                pats.append(line)
    return pats


def pages():
    pats = skip_patterns()
    out = []
    for dirpath, dirnames, filenames in os.walk('.'):
        dirnames[:] = [d for d in dirnames if d not in ('.git', '.github', 'node_modules', 'assets', 'vendor')]
        for fn in sorted(filenames):
            if not fn.endswith('.html') or fn == '404.html' or fn.startswith('_'):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), '.').replace(os.sep, '/')
            if rel.startswith('ar/'):
                continue
            if any(fnmatch.fnmatch(rel, p) for p in pats):
                continue
            # Never ask Google to index a page that tells it not to: a noindex page, or a
            # redirect stub that only routes to another page. Sweeping these by hand gets
            # overwritten by the next automated rebuild (59ff0e7 vs d4ababf), so the rule
            # lives here where the rebuild actually runs.
            try:
                html = open(os.path.join(dirpath, fn), encoding='utf-8', errors='replace').read()
            except OSError:
                continue
            if 'noindex' in html or 'اتنقلت لمقال كامل' in html or 'This topic moved' in html:
                continue
            # A page called heat-index.html is not a directory index: only strip the
            # filename when it IS index.html or sits at the end of a directory path.
            # Matching any name ending in "index.html" published heat- and uv- (404s).
            is_index = rel == 'index.html' or rel.endswith('/index.html')
            url = BASE + (rel[:-len('index.html')] if is_index else rel)
            out.append(url)
    return sorted(set(out))


def existing():
    if not os.path.exists(OUT):
        return {}
    body = open(OUT, encoding='utf-8').read()
    return dict(re.findall(r'<loc>\s*([^<\s]+)\s*</loc>\s*<lastmod>\s*([^<\s]+)\s*</lastmod>', body))


def render(urls, old):
    today = datetime.date.today().isoformat()
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        lines.append('<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, old.get(u, today)))
    lines.append('</urlset>')
    return '\n'.join(lines) + '\n'


def main():
    urls = pages()
    old = existing()
    body = render(urls, old)
    current = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    added = [u for u in urls if u not in old]
    gone = [u for u in old if u not in urls]
    print('pages on disk: %d | in sitemap before: %d | added: %d | dropped: %d' % (len(urls), len(old), len(added), len(gone)))
    for u in added[:20]:
        print('  + ' + u)
    for u in gone[:20]:
        print('  - ' + u)
    if '--check' in sys.argv:
        return 1 if body != current else 0
    if body != current:
        open(OUT, 'w', encoding='utf-8').write(body)
        print('sitemap.xml written')
    else:
        print('sitemap.xml already current')
    return 0


if __name__ == '__main__':
    sys.exit(main())
