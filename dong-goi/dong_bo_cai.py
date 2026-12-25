"""Đóng bộ cài docs/phat-hanh/HM-Ai-Office-Setup-<số bản>.exe từ commit mới nhất.

Chạy từ gốc dự án:  .venv\\Scripts\\python dong-goi\\dong_bo_cai.py [commit khác để đóng thử]
Cần Inno Setup 6 và .venv do cai-dat.bat tạo. Python đóng kèm là gói nhúng chính thức, chưa có thì tải từ python.org.
"""

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
TAM = GOC / "dong-goi" / "tam"
TEP = ["chay.py", "vanphong", "giao_dien", "ky-nang", "trung-gian", "HUONG-DAN.md", "README.md", "LICENSE"]
PYTHON = "3.13.17"  # cùng bản 3.13 với .venv: _cffi_backend chỉ chạy đúng bản đó
SHA = "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38"
# gói nhúng chỉ tìm mô-đun ở những chỗ ghi trong tệp này, không tự thêm thư mục của script đang chạy
PTH = "python313.zip\n.\nLib\\site-packages\n..\n..\\vanphong\n"


def git(*lenh) -> str:
    return subprocess.run(["git", "-C", str(GOC), *lenh], capture_output=True, check=True, text=True, encoding="utf-8").stdout


def goi_python() -> Path:
    f = TAM / f"python-{PYTHON}-embed-amd64.zip"
    if not f.exists():
        TAM.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(f"https://www.python.org/ftp/python/{PYTHON}/{f.name}", f)
    if hashlib.sha256(f.read_bytes()).hexdigest() != SHA:
        raise SystemExit(f"{f} không đúng mã sha256, hãy xóa rồi chạy lại.")
    return f


def xep(app: Path, commit: str):
    """Xếp đúng những gì sẽ nằm trong thư mục cài đặt."""
    shutil.rmtree(app, ignore_errors=True)
    app.mkdir(parents=True)
    git("archive", "--format=tar", "-o", str(TAM / "app.tar"), commit, "--", *TEP)
    with tarfile.open(TAM / "app.tar") as t:
        t.extractall(app, filter="data")
    # giờ của tệp kỹ năng là lần sửa cuối trong git: bộ cài chỉ đè khi bản của app mới hơn bản người dùng đã sửa
    for f in (app / "ky-nang").rglob("*"):
        if f.is_file():
            luc = int(git("log", "-1", "--format=%ct", "--", f.relative_to(app).as_posix()))
            os.utime(f, (luc, luc))
    with zipfile.ZipFile(goi_python()) as z:
        z.extractall(app / "python")
    (app / "python" / "python313._pth").write_text(PTH, "utf-8")
    shutil.copytree(GOC / ".venv" / "Lib" / "site-packages", app / "python" / "Lib" / "site-packages",
                    ignore=shutil.ignore_patterns("pip", "pip-*", "__pycache__", "*.jar"))


def main():
    app = TAM / "app"
    xep(app, sys.argv[1] if len(sys.argv) > 1 else "HEAD")
    ban = re.search(r'PHIEN_BAN = "(.+?)"', (app / "vanphong" / "__init__.py").read_text("utf-8"))[1]
    iscc = next(p for p in (Path(os.environ[g]) / d / "Inno Setup 6" / "ISCC.exe" for g, d in (("LOCALAPPDATA", "Programs"), ("PROGRAMFILES(X86)", ""))) if p.exists())
    ra = GOC / "docs" / "phat-hanh"
    ra.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(iscc), "/Qp", f"/DPhienBan={ban}", f"/O{ra}", str(GOC / "dong-goi" / "bo-cai.iss")], check=True)
    f = ra / f"HM-Ai-Office-Setup-{ban}.exe"
    print(f"{f}\n{f.stat().st_size / 1e6:.1f} MB\nsha256 {hashlib.sha256(f.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
