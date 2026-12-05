#!/usr/bin/env python3
"""
Tạo thiệp nhà gái (codau.html) từ thiệp nhà trai (index.html).

Chỉ sửa index.html, rồi chạy lại script này (build_single.py cũng tự chạy nó),
nên hai thiệp luôn giống nhau, chỉ khác những chỗ trong REPLACE bên dưới.
Lời chúc của khách ở cả hai thiệp vẫn lưu chung một Google Sheet.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "index.html", ROOT / "codau.html"

MAP_CODAU = "https://maps.app.goo.gl/59LTmnVuz9dVCiN58"
ADDR_CODAU = "Thôn An Nội - Xã Bình An - Tỉnh Ninh Bình"

# (chuỗi trong thiệp chú rể, chuỗi thay cho thiệp cô dâu, số lần xuất hiện)
REPLACE = [
    ("<h3>LỄ THÀNH HÔN</h3>", "<h3>LỄ VU QUY</h3>", 1),
    ("Vào lúc 13:00 - Chủ Nhật", "Vào lúc 11:40 - Chủ Nhật", 1),
    ("Thôn Đồng Tâm - Xã Bình Giang - Tỉnh Ninh Bình", ADDR_CODAU, 2),
    ("https://maps.app.goo.gl/DzUbz71HpEagBeyk9", MAP_CODAU, 2),
    ("new Date('2026-12-20T13:00:00+07:00')", "new Date('2026-12-20T11:40:00+07:00')", 1),
]


def make():
    html = SRC.read_text(encoding="utf-8")
    for old, new, n in REPLACE:
        found = html.count(old)
        if found != n:
            raise SystemExit(f"✘ make_codau: '{old}' xuất hiện {found} lần trong index.html (cần {n}). "
                             "Hãy sửa REPLACE trong make_codau.py cho khớp.")
        html = html.replace(old, new)
    OUT.write_text(html, encoding="utf-8")
    return OUT


if __name__ == "__main__":
    print(f"✔ Đã tạo {make().relative_to(ROOT)}")
