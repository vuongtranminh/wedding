#!/usr/bin/env python3
"""
Gộp thiệp cưới thành MỘT file HTML duy nhất (không cần thư mục assets đi kèm).

Cách dùng:
    python3 build_single.py                 # tạo dist/thiep-chure.html và dist/thiep-codau.html
    python3 build_single.py -i index.html -o thiep.html   # chỉ gộp 1 file, tự chọn tên
    python3 build_single.py --no-remote     # chỉ nhúng file trong máy, giữ link mạng (font, ảnh mẫu)

Script sẽ:
  - nhúng ảnh, nhạc trong máy (assets/...) vào thẳng HTML dưới dạng base64
  - tải Google Fonts (cả file font .woff2) và nhúng vào <style>
  - tải các ảnh từ mạng (ví dụ ảnh mẫu Unsplash) và nhúng luôn
  - bỏ các thẻ <link rel="preconnect"> không còn cần
Chỉ dùng thư viện có sẵn của Python 3, không cần cài thêm gì.
"""
import argparse
import base64
import mimetypes
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")  # để Google Fonts trả về woff2

mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("audio/mpeg", ".mp3")
mimetypes.add_type("image/webp", ".webp")

_cache = {}
stats = {"local": 0, "remote": 0, "bytes": 0, "failed": []}


def fetch(url):
    if url in _cache:
        return _cache[url]
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data, ctype = r.read(), r.headers.get_content_type()
    _cache[url] = (data, ctype)
    return data, ctype


def data_uri(data, mime):
    stats["bytes"] += len(data)
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def is_remote(u):
    return u.startswith(("http://", "https://", "//"))


def embed(url, base_dir, allow_remote):
    """Trả về data URI cho url (đường dẫn trong máy hoặc link mạng); giữ nguyên nếu không nhúng được."""
    u = url.strip().strip("'\"")
    if not u or u.startswith(("data:", "#", "mailto:", "tel:", "javascript:")):
        return url
    try:
        if is_remote(u):
            if not allow_remote:
                return url
            full = "https:" + u if u.startswith("//") else u
            data, ctype = fetch(full)
            mime = ctype if ctype and ctype != "application/octet-stream" else (mimetypes.guess_type(full.split("?")[0])[0] or ctype)
            stats["remote"] += 1
            return data_uri(data, mime)
        path = (base_dir / u.split("?")[0].split("#")[0]).resolve()
        if not path.is_file():
            stats["failed"].append(u)
            return url
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        stats["local"] += 1
        return data_uri(path.read_bytes(), mime)
    except Exception as e:  # mạng lỗi, file thiếu... -> giữ nguyên link
        stats["failed"].append(f"{u} ({e})")
        return url


def inline_css_urls(css, base, allow_remote):
    def rep(m):
        inner = m.group(1).strip().strip("'\"")
        if inner.startswith("data:") or inner.startswith("#"):
            return m.group(0)
        if is_remote(base) and not is_remote(inner):          # url tương đối trong file CSS trên mạng
            inner = urllib.request.urljoin(base, inner)
        return f'url("{embed(inner, ROOT, allow_remote)}")'
    return re.sub(r"url\(\s*([^)]+?)\s*\)", rep, css)


def build(src, out, allow_remote):
    html = src.read_text(encoding="utf-8")

    # 1) bỏ preconnect
    html = re.sub(r'\s*<link[^>]+rel=["\']preconnect["\'][^>]*>', "", html)

    # 2) stylesheet ngoài (Google Fonts...) -> <style> nhúng sẵn font
    def link_rep(m):
        tag = m.group(0)
        href = re.search(r'href=["\']([^"\']+)["\']', tag).group(1).replace("&amp;", "&")
        try:
            if is_remote(href):
                if not allow_remote:
                    return tag
                css = fetch(href)[0].decode("utf-8")
            else:
                css = (ROOT / href).read_text(encoding="utf-8")
            return "<style>\n" + inline_css_urls(css, href, allow_remote) + "\n</style>"
        except Exception as e:
            stats["failed"].append(f"{href} ({e})")
            return tag
    html = re.sub(r'<link[^>]+rel=["\']stylesheet["\'][^>]*>', link_rep, html)

    # 3) url(...) trong <style> và style="..."
    html = re.sub(r"(<style[^>]*>)(.*?)(</style>)",
                  lambda m: m.group(1) + inline_css_urls(m.group(2), "", allow_remote) + m.group(3),
                  html, flags=re.S)

    # 4) src="..." của img / audio / video / source / script
    def src_rep(m):
        return f'{m.group(1)}="{embed(m.group(2), ROOT, allow_remote)}"'
    parts = re.split(r"(<!--.*?-->)", html, flags=re.S)          # bỏ qua phần ghi chú <!-- -->
    html = "".join(p if p.startswith("<!--") else re.sub(r'(?<![\w-])(src|poster)="([^"]+)"', src_rep, p)
                   for p in parts)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def report(out):
    size = out.stat().st_size / 1024 / 1024
    print(f"✔ Đã tạo {out.relative_to(ROOT)}  ({size:.2f} MB)")


def main():
    ap = argparse.ArgumentParser(description="Gộp thiệp cưới thành 1 file HTML duy nhất")
    ap.add_argument("-i", "--input", help="file HTML nguồn (bỏ trống: build cả thiệp chú rể và cô dâu)")
    ap.add_argument("-o", "--output", default="dist/thiep-cuoi.html", help="file đầu ra (dùng kèm -i)")
    ap.add_argument("--no-remote", action="store_true", help="không tải/nhúng tài nguyên trên mạng")
    a = ap.parse_args()

    if a.input:
        jobs = [(ROOT / a.input, ROOT / a.output)]
    else:
        import make_codau                      # tạo codau.html từ index.html
        make_codau.make()
        jobs = [(ROOT / "index.html", ROOT / "dist/thiep-chure.html"),
                (ROOT / "codau.html", ROOT / "dist/thiep-codau.html")]

    for src, out in jobs:
        if not src.is_file():
            sys.exit(f"Không tìm thấy {src}")
        build(src, out, allow_remote=not a.no_remote)
        report(out)
    print(f"  nhúng {stats['local']} file trong máy, {stats['remote']} tài nguyên từ mạng")
    if stats["failed"]:
        print("  ⚠ Không nhúng được (vẫn giữ link gốc):")
        for f in stats["failed"]:
            print("   -", f)


if __name__ == "__main__":
    main()
