"""Rebuild 4K-only playlist from upstream, keeping only fast, live channels.
Fast = HTTP 200, m3u8 content, opens in under 5 seconds.
Run by GitHub Actions daily (see .github/workflows/update-4k.yml).
"""
import re, time, urllib.request, concurrent.futures
SOURCES = [
    "https://raw.githubusercontent.com/lilei6900s/iptv/main/iptv.m3u",
    "https://raw.githubusercontent.com/suxuang/myIPTV/main/ipv4.m3u",
    "https://raw.githubusercontent.com/txuyang17/IPTV-URL/main/aishang.m3u",
    "https://raw.githubusercontent.com/acgotaku/iptv/master/cctv.m3u",
]
UA = {'User-Agent': 'Mozilla/5.0'}
def fetch(url, timeout=20):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode('utf-8', errors='ignore')
    except Exception:
        return ''

def check(entry):
    name, line, url = entry
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=5) as r:
            body = r.read(2048)
            dt = time.time() - t0
            ct = r.headers.get('Content-Type', '')
            if r.status == 200 and dt < 5 and (b'#EXTM3U' in body or 'mpegurl' in ct or 'm3u8' in ct):
                return (name, line, url, round(dt, 2))
    except Exception:
        pass
    return None

def main():
    candidates = []
    seen = set()
    for src in SOURCES:
        txt = fetch(src)
        lines = txt.splitlines()
        i = 0
        while i < len(lines):
            line = lines[i]
            if line.startswith('#EXTINF'):
                j = i + 1
                while j < len(lines) and (not lines[j].strip() or lines[j].startswith('#')):
                    j += 1
                if j >= len(lines):
                    break
                u = lines[j].strip()
                if re.search(r'4K|2160|超高清', line, re.I):
                    name = line.rsplit(',', 1)[-1].strip() if ',' in line else line
                    if name.lower() not in seen:
                        seen.add(name.lower())
                        candidates.append((name, line, u))
                i = j + 1
            else:
                i += 1
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        results = [r for r in ex.map(check, candidates) if r]
    results.sort(key=lambda x: x[3])
    out = ['#EXTM3U x-tvg-url="https://cdn.jsdelivr.net/gh/lilei6900s/iptv@main/epg/epg.xml"', '']
    for name, line, url, dt in results:
        out += [line, url, '']
    open('iptv-4k.m3u', 'w', encoding='utf-8').write('\n'.join(out))
    print(f"fast 4K channels kept: {len(results)}")
    for name, line, url, dt in results:
        print(f"  {dt}s  {name}")

if __name__ == '__main__':
    main()
