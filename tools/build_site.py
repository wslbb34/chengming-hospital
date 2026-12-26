#!/usr/bin/env python3
"""Build 澄明医院药物临床试验机构独立站点 from the original observer snapshot."""
from pathlib import Path
import sys, urllib.request, urllib.parse

RAW = 'https://raw.githubusercontent.com/wslbb34/gybiomed-observer/c321dc5009d82e18558fceab8d63f7d50211d518/'

def fetch_bytes(rel: str) -> bytes:
    url = RAW + urllib.parse.quote(rel, safe='/')
    req = urllib.request.Request(url, headers={'User-Agent': 'chengming-site-builder'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def fetch_text(rel: str) -> str:
    return fetch_bytes(rel).decode('utf-8')

def transform_hospital(html: str) -> str:
    html = html.replace('href="../冷链监测旧节点/"', 'href="冷链监测旧节点/"')
    html = html.replace('href="../" target="_blank"', 'href="https://gbio.duckdns.org/" target="_blank"')
    html = html.replace('href="../衡济生物官网/" target="_blank"', 'href="https://hj.gbio.duckdns.org/" target="_blank"')
    if 'href="../' in html:
        raise SystemExit('hospital leftover parent href')
    return html

def transform_coldtrace(html: str) -> str:
    html = html.replace('href="../澄明医院药物临床试验机构/"', 'href="../"')
    if 'href="../澄明医院' in html:
        raise SystemExit('ColdTrace leftover old href')
    return html

def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')

def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit('usage: build_site.py <site_dir>')
    site = Path(sys.argv[1]).resolve()
    site.mkdir(parents=True, exist_ok=True)

    write(site / 'index.html', transform_hospital(fetch_text('澄明医院药物临床试验机构/index.html')))
    write(site / '冷链监测旧节点/index.html', transform_coldtrace(fetch_text('冷链监测旧节点/index.html')))
    write(site / 'CNAME', 'chengming.gbio.duckdns.org\n')
    write(site / '.nojekyll', '')
    write(site / 'robots.txt', 'User-agent: *\nDisallow: /\n')

    assets = [
        'hero_hospital.jpg', 'news_pharmacy.jpg', 'news_qa.jpg', 'news_training.jpg',
    ]
    for name in assets:
        rel = '澄明医院药物临床试验机构/assets/' + name
        dest = site / 'assets' / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        data = fetch_bytes(rel)
        if len(data) < 256:
            raise SystemExit(f'asset too small: {name}')
        if not dest.exists() or dest.read_bytes() != data:
            dest.write_bytes(data)
        print(f'assets/{name}: {len(data)} bytes')

    print('Build complete:', site)

if __name__ == '__main__':
    main()
