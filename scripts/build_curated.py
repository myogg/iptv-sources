#!/usr/bin/env python3
"""Build a compact CCTV + satellite-TV M3U playlist from public upstreams."""
from collections import defaultdict
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
import ipaddress
import re
import sys

SOURCES = [
    ("Guovin-IPv4", "https://raw.githubusercontent.com/Guovin/iptv-api/gd/output/ipv4/result.m3u"),
    ("cupid940322", "https://raw.githubusercontent.com/cupid940322/iptv-playlist/main/result.m3u8"),
    ("CCSH-lite", "https://raw.githubusercontent.com/CCSH/IPTV/main/live_lite.m3u"),
]
CCTV_RE = re.compile(r"^(?:CCTV|央视)", re.I)

def is_wanted(extinf: str) -> bool:
    name = extinf.split(",", 1)[-1].strip() if "," in extinf else ""
    compact = re.sub(r"\\s+", "", name)
    return bool(CCTV_RE.match(compact) or "卫视" in compact)

def usable_url(line: str) -> bool:
    if not line.startswith(("http://", "https://")):
        return False
    try:
        host = urlsplit(line).hostname
        if host:
            try:
                if ipaddress.ip_address(host).version == 6:
                    return False
            except ValueError:
                pass
        return True
    except Exception:
        return False

def parse_blocks(text: str):
    lines = text.replace("\\ufeff", "").splitlines()
    blocks, current = [], []
    for line in lines:
        line = line.strip()
        if line.startswith("#EXTINF:"):
            if current:
                blocks.append(current)
            current = [line]
        elif current and line:
            current.append(line)
    if current:
        blocks.append(current)
    return blocks

def main():
    collected = defaultdict(list)
    successes = 0
    for label, url in SOURCES:
        try:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0 IPTV-curator/1.0"})
            with urlopen(req, timeout=45) as response:
                data = response.read().decode("utf-8-sig", errors="replace")
            blocks = parse_blocks(data)
            successes += 1
            for block in blocks:
                if not is_wanted(block[0]):
                    continue
                name = block[0].split(",", 1)[-1].strip()
                for index, line in enumerate(block):
                    if not usable_url(line):
                        continue
                    routes = collected[name]
                    if len(routes) >= 3 or any(route[-1] == line for route in routes):
                        continue
                    routes.append(block[:index + 1])
        except Exception as exc:
            print(f"WARN: {label} unavailable: {exc}", file=sys.stderr)

    if successes == 0:
        raise SystemExit("All upstream playlists failed; refusing to overwrite the current playlist.")
    if not collected:
        raise SystemExit("No CCTV/satellite channels matched; refusing to publish an empty playlist.")

    output = ['#EXTM3U x-tvg-url="https://live.fanmingming.cn/e.xml"']
    def sort_key(name):
        return (0 if CCTV_RE.match(re.sub(r"\\s+", "", name)) else 1, name)
    entries = 0
    for name in sorted(collected, key=sort_key):
        for block in collected[name]:
            output.extend(block)
            entries += 1

    with open("cn_cctv_satellite.m3u8", "w", encoding="utf-8", newline="\\n") as f:
        f.write("\\n".join(output) + "\\n")
    print(f"Published {len(collected)} channel labels and {entries} routes from {successes}/{len(SOURCES)} upstreams.")

if __name__ == "__main__":
    main()
