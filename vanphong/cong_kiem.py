"""Cổng kiểm tra tự động (mục 4.6): chạy trước khi trưởng nhóm đọc code, không tốn lượt AI.

1. Phạm vi tệp: tệp đổi nằm ngoài phạm vi thì trượt ngay.
2. Lệnh test và 3. lệnh kiểm lỗi: do người dùng duyệt trong cài đặt dự án (app đoán sẵn để duyệt).
"""

import json
import subprocess
from pathlib import Path

from .tien_ich import KHONG_HIEN_CUA_SO, TREN_WINDOWS
from .tien_trinh import ViecNhom
from .tim_lenh import lam_moi_path

THOI_HAN_GIAY = 600
KHONG_DOI = {"dat": True, "tep_ngoai": [], "tep_doi": [],  # tạo ảnh trên web, tra cứu…: lệnh test hỏng cũng không phải lỗi của việc
             "phan": [{"ten": "Việc không đổi tệp nào nên không chạy lệnh test", "dat": True, "chua_kiem": True, "ra": ""}]}


def doan_lenh(du_an: str) -> dict:
    """Đoán lệnh test / kiểm lỗi theo tệp có trong dự án. Người dùng duyệt hoặc sửa."""
    p = Path(du_an)
    test, kiem = "", ""
    pkg = p / "package.json"
    if pkg.exists():
        try:
            sc = (json.loads(pkg.read_text("utf-8-sig")).get("scripts") or {})
        except (ValueError, OSError):
            sc = {}
        if "test" in sc and "no test specified" not in str(sc["test"]):
            test = "npm test"
        if "lint" in sc:
            kiem = "npm run lint"
        elif (p / "tsconfig.json").exists():
            kiem = "npx tsc --noEmit"
    elif (p / "Cargo.toml").exists():
        test, kiem = "cargo test", "cargo check"
    elif (p / "go.mod").exists():
        test, kiem = "go test ./...", "go vet ./..."
    else:
        py = list(p.glob("*.py")) + list(p.glob("*/*.py"))
        if py:
            dung_pytest = (p / "pytest.ini").exists() or (p / "conftest.py").exists() or (
                (p / "pyproject.toml").exists() and "pytest" in (p / "pyproject.toml").read_text("utf-8", errors="ignore"))
            co_test = any(f.name.startswith("test") for f in py) or (p / "tests").is_dir()
            # -B: không để lại __pycache__ trong dự án
            if dung_pytest:
                test = "python -B -m pytest -q -p no:cacheprovider"
            elif co_test:
                test = "python -B -m unittest discover" + (" -s tests" if (p / "tests").is_dir() else "")
            pyproject = (p / "pyproject.toml").read_text("utf-8", errors="ignore") if (p / "pyproject.toml").exists() else ""
            if (p / "ruff.toml").exists() or "[tool.ruff" in pyproject:
                kiem = "ruff check ."
            elif (p / ".flake8").exists() or (p / "setup.cfg").exists() and "flake8" in (p / "setup.cfg").read_text("utf-8", errors="ignore"):
                kiem = "python -m flake8"
    return {"test": test, "kiem_loi": kiem}


def chay_lenh_shell(lenh: str, cwd: str, thoi_gian: float = THOI_HAN_GIAY) -> tuple[int, str]:
    """Lệnh người dùng đã duyệt, chạy qua cmd (Windows) hoặc sh."""
    # Windows: truyền nguyên chuỗi; /s bỏ cặp ngoặc kép ngoài cùng nên lệnh của người dùng giữ nguyên dấu ngoặc
    ts = f'cmd /d /s /c "{lenh}"' if TREN_WINDOWS else ["sh", "-c", lenh]
    lam_moi_path()  # AI có thể vừa cài công cụ mà lệnh này cần
    nhom = ViecNhom()  # quá giờ phải tắt cả cây: chỉ tắt cmd thì lệnh test còn chạy, giữ ống ra và app đứng đợi
    try:
        p = subprocess.Popen(ts, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                             errors="replace", stdin=subprocess.DEVNULL, creationflags=KHONG_HIEN_CUA_SO)
        da_gan = nhom.gan(p)
        try:
            ra, loi = p.communicate(timeout=thoi_gian)
        except subprocess.TimeoutExpired:
            if not (da_gan and nhom.tat()):
                p.kill()
            p.communicate()
            return -1, f"Quá {int(thoi_gian // 60)} phút, đã dừng."
        return p.returncode, (ra + loi).strip()[-3000:]
    except OSError as e:
        return -1, str(e)
    finally:
        nhom.dong()


def chay_cong(cwd: str, tep_doi: list[str], tep_ngoai: list[str], lenh: dict) -> dict:
    phan = []
    if tep_ngoai:
        phan.append({"ten": "Phạm vi tệp", "dat": False,
                     "ra": "Sửa tệp ngoài phạm vi được giao: " + ", ".join(tep_ngoai[:20])})
        return {"dat": False, "phan": phan, "tep_ngoai": tep_ngoai, "tep_doi": tep_doi}
    phan.append({"ten": "Phạm vi tệp", "dat": True, "ra": f"{len(tep_doi)} tệp, đều trong phạm vi"})
    if lenh.get("da_duyet"):
        for k, ten in (("test", "Lệnh test"), ("kiem_loi", "Lệnh kiểm lỗi")):
            if lenh.get(k):
                ma, ra = chay_lenh_shell(lenh[k], cwd)
                phan.append({"ten": f"{ten}: {lenh[k]}", "dat": ma == 0, "ra": ra[-1500:]})
                if ma != 0:
                    break
    if not (lenh.get("da_duyet") and lenh.get("test")):
        # không chặn việc (dự án không phải phần mềm cũng qua đây), nhưng không được hiện như đã kiểm
        phan.append({"ten": "Chưa có lệnh test: phần này chưa được chạy thử tự động (đặt trong Cài đặt dự án)",
                     "dat": True, "chua_kiem": True, "ra": ""})
    return {"dat": all(x["dat"] for x in phan), "phan": phan, "tep_ngoai": [], "tep_doi": tep_doi}


def tom_tat(kq: dict) -> str:
    dong = []
    for x in kq.get("phan", []):
        dau = "⚠ " if x.get("chua_kiem") else "✅ " if x["dat"] else "❌ "
        dong.append(dau + x["ten"] + ("" if x["dat"] else f"\n{x['ra']}"))
    return "\n".join(dong)
