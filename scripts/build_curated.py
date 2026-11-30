#!/usr/bin/env python3
"""Build and speed-rank a compact CCTV + satellite-TV M3U playlist."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import Request, urlopen
from urllib.parse import urljoin, urlsplit
import ipaddress
import re
import time
import sys

SOURCES = [
    ("Guovin-IPv4", "https://raw.githubusercontent.com/Guovin/iptv-api/gd/output/ipv4/result.m3u"),
    ("cupid940322", "https://raw.githubusercontent.com/cupid940322/iptv-playlist/main/result.m3u8"),
    ("CCSH-lite", "https://raw.githubusercontent.com/CCSH/IPTV/main/live_lite.m3u"),
]
CCTV_RE = re.compile(r"^(?:CCTV|央视)", re.I)
TIMEOUT = 8
MAX_ROUTES = 3
MAX_CANDIDATES_PER_CHANNEL = 12
WORKERS = 20
READ_SIZE = 64 * 1024

def canonical_name(name: str) -> str:
    name = re.sub(r"\s+", "", name.strip())
    match = re.match(r"^CCTV[-_ ]?(\d{1,2})(\+?)", name, re.I)
    if match:
        return f"CCTV-{int(match.group(1))}{match.group(2)}"
    match = re.match(r"^CCTV[-_ ]?(4K|8K)", name, re.I)
    if match:
        return f"CCTV-{match.group(1).upper()}"
    return re.sub(r"(高清|超高清|超清|标清|FHD|HD)$", "", name, flags=re.I)

def is_wanted(extinf: str) -> bool:
    name = extinf.split(",", 1)[-1].strip() if "," in extinf else ""
    compact = re.sub(r"\s+", "", name)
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
    lines = text.replace("\ufeff", "").splitlines()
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

def rename_extinf(line: str, name: str) -> str:
    line = re.sub(r'(?i)(tvg-name=")[^"]*(")', lambda m: m.group(1) + name + m.group(2), line)
    if "," in line:
        line = line.split(",", 1)[0] + "," + name
    return line

def request_bytes(url: str, limit: int):
    req = Request(url, headers={
        "User-Agent": "Mozilla/5.0 IPTV-speed-check/1.0",
        "Range": f"bytes=0-{limit - 1}",
        "Accept": "*/*",
    })
    started = time.monotonic()
    with urlopen(req, timeout=TIMEOUT) as response:
        first_byte = time.monotonic()
        data = response.read(limit)
    return data, first_byte - started, time.monotonic() - started

def probe(url: str):
    """Check HTTP delivery; for HLS, also fetch the first media segment."""
    try:
        data, ttfb, elapsed = request_bytes(url, READ_SIZE)
        if not data:
            return None
        sample = data.lstrip()
        if sample.startswith(b"#EXTM3U"):
            playlist = sample.decode("utf-8", errors="replace")
            target = None
            for line in playlist.splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    target = urljoin(url, line)
                    break
            if not target:
                return None
            # A variant playlist is followed once more to reach a media segment.
            if target.lower().split("?", 1)[0].endswith(".m3u8"):
                nested, _, _ = request_bytes(target, 32 * 1024)
                for line in nested.decode("utf-8", errors="replace").splitlines():
                    line = line.strip()
                    if line and not line.startswith("#"):
                        target = urljoin(target, line)
                        break
            segment, seg_ttfb, seg_elapsed = request_bytes(target, READ_SIZE)
            if len(segment) < 1024:
                return None
            total = ttfb + seg_ttfb
            duration = max(elapsed + seg_elapsed, 0.001)
            return (total, len(segment) / duration, len(segment))
        if len(data) < 1024:
            return None
        return (ttfb, len(data) / max(elapsed, 0.001), len(data))
    except Exception:
        return None

def main():
    candidates = defaultdict(list)
    successes = 0
    for label, url in SOURCES:
        try:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0 IPTV-curator/1.0"})
            with urlopen(req, timeout=45) as response:
                data = response.read().decode("utf-8-sig", errors="replace")
            successes += 1
            for block in parse_blocks(data):
                if not is_wanted(block[0]):
                    continue
                original_name = block[0].split(",", 1)[-1].strip()
                name = canonical_name(original_name)
                for index, line in enumerate(block):
                    if not usable_url(line):
                        continue
                    url_line = line.strip()
                    if len(candidates[name]) >= MAX_CANDIDATES_PER_CHANNEL or any(item[1] == url_line for item in candidates[name]):
                        continue
                    normalized = block[:index + 1]
                    normalized[0] = rename_extinf(normalized[0], name)
                    candidates[name].append((normalized, url_line))
        except Exception as exc:
            print(f"WARN: {label} unavailable: {exc}", file=sys.stderr)

    if successes == 0:
        raise SystemExit("All upstream playlists failed; refusing to overwrite the current playlist.")
    if not candidates:
        raise SystemExit("No CCTV/satellite channels matched; refusing to publish an empty playlist.")

    jobs = {}
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for name, items in candidates.items():
            for block, url in items:
                jobs[pool.submit(probe, url)] = (name, block, url)

        ranked = defaultdict(list)
        checked = 0
        for future in as_completed(jobs):
            name, block, url = jobs[future]
            result = future.result()
            checked += 1
            if result:
                ttfb, throughput, received = result
                ranked[name].append((ttfb, -throughput, block, url))
        print(f"Speed check: {checked} candidate routes, {sum(map(len, ranked.values()))} passed.")

    output = ['#EXTM3U x-tvg-url="https://live.fanmingming.cn/e.xml"']
    def sort_key(name):
        match = re.match(r"^CCTV-(\d+)(\+?)$", name)
        if match:
            return (0, int(match.group(1)), 1 if match.group(2) else 0, name)
        if name.startswith(("CCTV", "央视")):
            return (1, 0, 0, name)
        return (2, 0, 0, name)

    entries = 0
    for name in sorted(ranked, key=sort_key):
        # Lowest time-to-first-byte first; throughput breaks ties.
        for _, _, block, _ in sorted(ranked[name], key=lambda x: (x[0], x[1]))[:MAX_ROUTES]:
            output.extend(block)
            entries += 1

    if entries == 0:
        raise SystemExit("No routes passed the speed check; refusing to overwrite the current playlist.")
    with open("cn_cctv_satellite.m3u8", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(output) + "\n")
    print(f"Published {len(ranked)} channel names and {entries} speed-checked routes from {successes}/{len(SOURCES)} upstreams.")

if __name__ == "__main__":
    main()
