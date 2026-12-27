import argparse
import json
import os
import re
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
ID_PATTERN = re.compile(r"[A-Za-z0-9_.-]+")


class ResolutionError(ValueError):
    """Yayın adresi doğrulanamadığında güvenli açıklama."""



def read_channels(path):
    channels = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(channels, list):
        raise ValueError("channels.json bir liste olmalı.")
    seen = set()
    for channel in channels:
        ident = channel["id"]
        name = channel["name"]
        url = channel["url"]
        if not isinstance(ident, str) or not ID_PATTERN.fullmatch(ident) or ident in seen:
            raise ValueError("Kanal id değerleri benzersiz olmalı ve yalnızca harf, rakam, _, . veya - içermeli.")
        if not isinstance(name, str) or not name.strip() or any(c in name for c in '\r\n'):
            raise ValueError("Geçersiz kanal adı.")
        if not isinstance(url, str) or urlsplit(url).scheme not in ("http", "https") or not urlsplit(url).netloc:
            raise ValueError("Geçersiz kanal adresi.")
        seen.add(ident)
    return channels


def resolve(url):
    request = urllib.request.Request(url, headers={"User-Agent": "M3U-Playlist-Updater/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        final = response.geturl()
        mime = response.headers.get_content_type()
    parsed = urlsplit(final)
    if parsed.scheme not in ("http", "https") or not parsed.netloc or any(c in final for c in '\r\n'):
        raise ResolutionError("Geçersiz yönlendirme.")
    if not (parsed.path.lower().endswith(".m3u8") or mime in ("application/vnd.apple.mpegurl", "application/x-mpegurl")):
        raise ResolutionError("Son adres M3U8 olarak doğrulanamadı.")
    return final


def old_entries(path):
    if not path.exists():
        return {}
    entries = {}
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    for index, line in enumerate(lines[:-1]):
        match = re.match(r'#EXTINF:-1 tvg-id="([A-Za-z0-9_.-]+)"', line)
        if match and lines[index + 1].startswith(("https://", "http://")):
            entries[match.group(1)] = lines[index + 1]
    return entries


def update(config, output):
    channels = read_channels(config)
    previous = old_entries(output)
    lines = ["#EXTM3U"]
    failures = 0
    successes = 0
    for channel in channels:
        if not channel.get("enabled", True):
            continue
        ident = channel["id"]
        try:
            url = resolve(channel["url"])
            successes += 1
            print(f"{ident}: güncellendi", flush=True)
        except Exception as exc:
            failures += 1
            url = previous.get(ident)
            if isinstance(exc, ResolutionError):
                reason = str(exc)
            elif isinstance(exc, urllib.error.HTTPError):
                reason = f"HTTP {exc.code}"
            else:
                reason = type(exc).__name__
            message = f"{ident}: {reason}; " + ("eski adres korundu" if url else "listeye eklenmedi")
            print(message, flush=True)
            if os.environ.get("GITHUB_ACTIONS") == "true":
                print(f"::warning::{message}", flush=True)
        if url:
            lines.extend([f'#EXTINF:-1 tvg-id="{ident}",{channel["name"]}', url])
    if successes == 0 and any(c.get("enabled", True) for c in channels):
        raise RuntimeError("Hiçbir yayın alınamadı. Mevcut liste değiştirilmedi.")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    temporary.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(temporary, output)
    return failures


def main():
    parser = argparse.ArgumentParser(description="M3U kanal listesini günceller.")
    parser.add_argument("--config", type=Path, default=ROOT / "channels.json")
    parser.add_argument("--output", type=Path, default=ROOT / "kanallar.m3u")
    parser.add_argument("--watch", action="store_true", help="Yerelde sürekli çalıştır")
    parser.add_argument("--interval", type=int, default=600)
    args = parser.parse_args()
    if args.interval < 1:
        parser.error("Aralık en az 1 saniye olmalı.")
    try:
        while True:
            try:
                failures = update(args.config, args.output)
                print(datetime.now(timezone.utc).isoformat(), "Liste yazıldı.", flush=True)
                if not args.watch:
                    return 0
            except Exception as exc:
                print(f"Güncelleme başarısız: {type(exc).__name__}", flush=True)
                if not args.watch:
                    return 1
            time.sleep(args.interval)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
