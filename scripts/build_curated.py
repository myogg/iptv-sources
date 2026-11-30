#!/usr/bin/env python3
"""Build a compact CCTV + Chinese satellite-TV M3U playlist from public upstreams."""
from collections import defaultdict
from urllib.request import Request, urlopen
import re
import sys

SOURCES = [
    ("cs3306", "https://raw.githubusercontent.com/cs3306/IPTV-Sources/main/data/output/iptv_collection.m3u"),
    ("CCSH-lite", "https://raw.githubusercontent.com/CCSH/IPTV/main/live_lite.m3u"),
    ("cupid940322", "https://raw.githubusercontent.com/cupid940322/iptv-playlist/main/result.m3u8"),
    ("Guovin-IPv4", "https://raw.githubusercontent.com/Guovin/iptv-api/gd/output/ipv4/result.m3u"),
    ("best-fan", "https://raw.githubusercontent.com/best-fan/iptv-sources/main/cn_all.m3u8"),
]

CCTV_RE = re.compile(r"^(?:CCTV\s*[-_]?[0-9]{1,2}(?:\+|\s|$)|CCTV\s*(?:4K|8K)|央视\s*[-—]?[0-9一二三四五六七八九十]+)")
SATELLITE_NAMES = {
    "北京卫视", "东方卫视", "上海卫视", "江苏卫视", "浙江卫视", "湖南卫视",
    "安徽卫视", "山东卫视", "广东卫视", "深圳卫视", "天津卫视", "重庆卫视",
    "四川卫视", "河南卫视", "河北卫视", "山西卫视", "陕西卫视", "江西卫视",
    "湖北卫视", "广西卫视", "云南卫视", "贵州卫视", "甘肃卫视", "青海卫视",
    "宁夏卫视", "新疆卫视", "西藏卫视", "内蒙古卫视", "黑龙江卫视", "吉林卫视",
    "辽宁卫视", "东南卫视", "海峡卫视", "厦门卫视", "海南卫视", "兵团卫视",
    "三沙卫视", "安多卫视", "康巴卫视", "延边卫视", "金鹰纪实",
}

def is_wanted(extinf: str) -> bool:
    name = extinf.split(",", 1)[-1].strip() if "," in extinf else ""
    compact = re.sub(r"\s+", "", name)
    group_match = re.search(r'group-title="([^"]*)"', extinf, re.I)
    group = group_match.group(1) if group_match else ""
    if CCTV_RE.match(compact) or compact.startswith(("央视", "CCTV")):
        return True
    if "卫视" in compact or compact in SATELLITE_NAMES:
        return True
    # Some providers classify the channel by category but use an abbreviated name.
    if any(x in group for x in ("央视", "卫视")):
        return True
    return False

def parse_playlist(text: str):
    lines = [line.strip("\r") for line in text.replace("\ufeff", "").splitlines()]
    header = next((line for line in lines if line.startswith("#EXTM3U")), "#EXTM3U")
    blocks, current = [], []
    for line in lines:
        if line.startswith("#EXTINF:"):
            if current:
                blocks.append(current)
            current = [line]
        elif current and line.strip():
            current.append(line)
    if current:
        blocks.append(current)
    return header, blocks

def main():
    collected = defaultdict(list)
    successes = 0
    for label, url in SOURCES:
        try:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0 IPTV-curator/1.0"})
            with urlopen(req, timeout=45) as response:
                data = response.read().decode("utf-8-sig", errors="replace")
            _, blocks = parse_playlist(data)
            successes += 1
            for block in blocks:
                if not is_wanted(block[0]):
                    continue
                # One EXTINF block can contain options and a URL; retain the full block.
                urls = [x for x in block if x.startswith(("http://", "https://", "rtmp://", "rtsp://", "udp://", "rtp://"))]
                if not urls:
                    continue
                key = block[0].split(",", 1)[-1].strip()
                for url_line in urls:
                    if all(url_line != existing[-1] for existing in collected[key]):
                        collected[key].append(block[:block.index(url_line)+1])
        except Exception as exc:
            print(f"WARN: {label} unavailable: {exc}", file=sys.stderr)

    if successes == 0:
        raise SystemExit("All upstream playlists failed; refusing to overwrite the current playlist.")
    if not collected:
        raise SystemExit("No CCTV/satellite channels matched; refusing to publish an empty playlist.")

    output = ["#EXTM3U x-tvg-url=\"https://live.fanmingming.cn/e.xml\""]
    total = 0
    # Keep at most three distinct routes for each channel, to avoid huge duplicates.
    def order(name):
        return (0 if CCTV_RE.match(re.sub(r"\s+", "", name)) or name.startswith(("CCTV", "央视")) else 1, name)
    for name in sorted(collected, key=order):
        for block in collected[name][:3]:
            output.extend(block)
            total += 1

    with open("cn_cctv_satellite.m3u8", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(output) + "\n")
    print(f"Published {len(collected)} channel names and {total} playlist entries from {successes}/{len(SOURCES)} upstreams.")

if __name__ == "__main__":
    main()
