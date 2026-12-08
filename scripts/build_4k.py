import re, urllib.request
sources = [
    "https://raw.githubusercontent.com/lilei6900s/iptv/main/iptv.m3u",
    "https://raw.githubusercontent.com/suxuang/myIPTV/main/ipv4.m3u",
]
seen = set()
out = ['#EXTM3U x-tvg-url="https://cdn.jsdelivr.net/gh/lilei6900s/iptv@main/epg/epg.xml"', '']
for url in sources:
    try:
        txt = urllib.request.urlopen(url, timeout=20).read().decode('utf-8', errors='ignore')
    except Exception:
        continue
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
                    out += [line, u, '']
            i = j + 1
        else:
            i += 1
open('iptv-4k.m3u', 'w', encoding='utf-8').write('\n'.join(out))
print(f"4K channels: {len(seen)}")
