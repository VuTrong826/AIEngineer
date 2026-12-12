"""
Ghép dữ liệu chuẩn từ file 1 (HR_MASTER) vào file 2 (Danh sách hồ sơ nhân viên).

- Giữ nguyên cột "Mã nhân viên" của file 2.
- Ghép người theo họ tên (đúng tên, hoặc chỉ khác dấu); không ghép được thì ghép theo ngày sinh
  nếu ngày sinh đó chỉ có 1 người ở file 1.
- Họ và tên, Ngày sinh, Ngày thử việc: lấy từ file 1 (sheet "Data CBNV", nếu không có thì
  sheet "NGHỈ VIỆC") và ghi đè vào file 2 khi khác nhau.
- Ngày thử việc  <- "NGÀY NHẬN VIỆC" (cột G, nhóm THỬ VIỆC) của file 1.
- Ngày chính thức: file 1 KHÔNG có dữ liệu này, nên giữ nguyên giá trị của file 2
  (chỉ đánh dấu nếu lệch so với quy tắc ngày thử việc + 30 ngày).
- Nếu file 1 để trống một trường thì giữ nguyên giá trị file 2 (không xóa dữ liệu).

Chạy:  python mapping_hr.py
"""
import re
import unicodedata
import datetime as dt

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment

# ================== CẤU HÌNH ==================
FILE_1 = "/home/vutrong/Downloads/HR_MASTER_DATA_FILE_TU_DONG1.xlsx"            # file chuẩn
FILE_2 = "/home/vutrong/Downloads/Danh sách hồ sơ nhân viên_12.11.2026.xlsx"   # file cần điền
FILE_OUT = "Danh_sách_hồ_sơ_nhân_viên_12_11_2026_da_mapping.xlsx"

# File 1 - sheet "Data CBNV": dòng dữ liệu bắt đầu từ dòng 8
DATA_CBNV = {"sheet": "Data CBNV", "dong_dau": 8, "ten": "B", "ngay_sinh": "AC", "thu_viec": "G"}
# File 1 - sheet "NGHỈ VIỆC" (người đã nghỉ): dùng bổ sung khi không có ở Data CBNV
NGHI_VIEC = {"sheet": "NGHỈ VIỆC", "dong_dau": 8, "ten": "B", "ngay_sinh": "Q", "thu_viec": "E"}

# File 2: dòng tiêu đề và vị trí cột
F2_DONG_TIEU_DE = 4
F2_COT = {"ma": 1, "ten": 2, "ngay_sinh": 3, "thu_viec": 4, "chinh_thuc": 5}

TUOI_TOI_THIEU = 16        # ngày sinh ở file 1 cho tuổi nhỏ hơn mức này thì coi là bất thường, không ghi đè
SO_NGAY_THU_VIEC = 30      # quy tắc: ngày chính thức = ngày thử việc + 30 ngày
DINH_DANG_NGAY = "dd/mm/yyyy"
# ===============================================

VANG = PatternFill("solid", fgColor="FFF2CC")   # ô đã sửa
DO = PatternFill("solid", fgColor="F8CBAD")     # không tìm thấy trong file 1
CAM = PatternFill("solid", fgColor="FCE4D6")    # cần kiểm tra


def rong(v):
    return v is None or (not isinstance(v, str) and pd.isna(v)) or str(v).strip() == ""


def lam_sach(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s))).strip()


def khoa_ten(s):
    return lam_sach(s).casefold()


def bo_dau(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D")


def to_date(v):
    if rong(v):
        return None
    if isinstance(v, (pd.Timestamp, dt.datetime)):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, (int, float)):
        return (dt.datetime(1899, 12, 30) + dt.timedelta(days=float(v))).date()
    d = pd.to_datetime(str(v).strip(), dayfirst=True, errors="coerce")
    return None if pd.isna(d) else d.date()


def hien_thi(d):
    return d.strftime("%d/%m/%Y") if d else "(trống)"


def doc_file_1(wb):
    """Gom danh sách nhân viên từ file 1. Data CBNV được ưu tiên hơn NGHỈ VIỆC."""
    ds, da_co = [], set()
    for cau_hinh in (DATA_CBNV, NGHI_VIEC):
        ws = wb[cau_hinh["sheet"]]
        for r in range(cau_hinh["dong_dau"], ws.max_row + 1):
            ten = ws[f"{cau_hinh['ten']}{r}"].value
            if rong(ten) or not isinstance(ten, str):
                continue
            ten = lam_sach(ten)
            ns = to_date(ws[f"{cau_hinh['ngay_sinh']}{r}"].value)
            tv = to_date(ws[f"{cau_hinh['thu_viec']}{r}"].value)
            if cau_hinh is NGHI_VIEC and (khoa_ten(ten), ns) in da_co:
                continue
            if cau_hinh is NGHI_VIEC and any(
                    khoa_ten(ten) == khoa_ten(x["ten"]) and x["nguon"] == DATA_CBNV["sheet"] for x in ds):
                continue
            ds.append({"ten": ten, "ngay_sinh": ns, "thu_viec": tv, "nguon": cau_hinh["sheet"], "dong": r})
            da_co.add((khoa_ten(ten), ns))
    return ds


def main():
    ds = doc_file_1(load_workbook(FILE_1, data_only=True))

    # Bảng tra cứu
    theo_ten, theo_khong_dau, theo_ns = {}, {}, {}
    for i, p in enumerate(ds):
        theo_ten.setdefault(khoa_ten(p["ten"]), []).append(i)
        theo_khong_dau.setdefault(bo_dau(khoa_ten(p["ten"])), []).append(i)
        if p["ngay_sinh"]:
            theo_ns.setdefault(p["ngay_sinh"], []).append(i)

    def chon(ds_idx, ns2):
        if len(ds_idx) == 1:
            return ds_idx[0]
        for i in ds_idx:
            if ns2 and ds[i]["ngay_sinh"] == ns2:
                return i
        return ds_idx[0]

    def tim(ten2, ns2):
        """Trả về (chỉ số trong ds, cách ghép)."""
        k = khoa_ten(ten2)
        if k in theo_ten:
            return chon(theo_ten[k], ns2), "đúng tên"
        kd = bo_dau(k)
        if kd in theo_khong_dau:
            return chon(theo_khong_dau[kd], ns2), "khớp sau khi bỏ dấu"
        # Không ghép "tên gần giống": tên tiếng Việt chỉ khác 1 chữ (Thịnh/Thanh) đã là người khác.
        if ns2 and len(theo_ns.get(ns2, [])) == 1:
            return theo_ns[ns2][0], "ghép theo ngày sinh"
        return None, ""

    wb2 = load_workbook(FILE_2)
    ws = wb2.active
    cot_ten, cot_ns, cot_tv, cot_ct = (F2_COT[k] for k in ("ten", "ngay_sinh", "thu_viec", "chinh_thuc"))
    cot_ghi_chu = max(F2_COT.values()) + 1

    ws.cell(F2_DONG_TIEU_DE, cot_ghi_chu, "Ghi chú đối chiếu")
    ws.cell(F2_DONG_TIEU_DE, cot_ghi_chu)._style = ws.cell(F2_DONG_TIEU_DE, cot_ct)._style
    ws.column_dimensions[ws.cell(1, cot_ghi_chu).column_letter].width = 70

    nhat_ky = []   # (dòng, mã NV, trường, giá trị cũ, giá trị mới, nguồn)
    thong_ke = {"tong": 0, "khong_tim_thay": 0, "co_sua": 0, "khong_sua": 0}

    for r in range(F2_DONG_TIEU_DE + 1, ws.max_row + 1):
        ma = ws.cell(r, F2_COT["ma"]).value
        ten2 = ws.cell(r, cot_ten).value
        if rong(ten2):
            continue
        thong_ke["tong"] += 1
        ns2 = to_date(ws.cell(r, cot_ns).value)
        tv2 = to_date(ws.cell(r, cot_tv).value)
        ct2 = to_date(ws.cell(r, cot_ct).value)

        idx, cach = tim(ten2, ns2)
        ghi_chu = []

        if idx is None:
            thong_ke["khong_tim_thay"] += 1
            ghi_chu.append("Không tìm thấy trong file 1 - giữ nguyên, cần kiểm tra tay")
            for c in (cot_ten, cot_ns, cot_tv):
                ws.cell(r, c).fill = DO
        else:
            p = ds[idx]
            da_sua = []

            # Họ và tên
            if lam_sach(ten2) != p["ten"]:
                nhat_ky.append((r, ma, "Họ và tên", lam_sach(ten2), p["ten"], p["nguon"]))
                da_sua.append(f"Họ và tên (cũ: {lam_sach(ten2)})")
                ws.cell(r, cot_ten, p["ten"]).fill = VANG

            # Ngày sinh, Ngày thử việc
            for ten_truong, cot, cu, moi in (("Ngày sinh", cot_ns, ns2, p["ngay_sinh"]),
                                             ("Ngày thử việc", cot_tv, tv2, p["thu_viec"])):
                if ten_truong == "Ngày sinh" and moi is not None:
                    moc = p["thu_viec"] or tv2 or dt.date.today()
                    if (moc - moi).days / 365.25 < TUOI_TOI_THIEU:
                        ghi_chu.append(f"Ngày sinh file 1 ({hien_thi(moi)}) bất thường (dưới {TUOI_TOI_THIEU} tuổi) "
                                       f"- giữ nguyên {hien_thi(cu)}, cần kiểm tra lại file 1")
                        ws.cell(r, cot).fill = CAM
                        continue
                if moi is None:
                    if cu is not None and ten_truong == "Ngày thử việc" and p["nguon"] == DATA_CBNV["sheet"]:
                        ghi_chu.append(f"{ten_truong}: file 1 trống, giữ nguyên {hien_thi(cu)}")
                    elif cu is None:
                        ghi_chu.append(f"{ten_truong}: cả 2 file đều trống")
                    else:
                        ghi_chu.append(f"{ten_truong}: file 1 trống, giữ nguyên {hien_thi(cu)}")
                    continue
                if cu != moi:
                    nhat_ky.append((r, ma, ten_truong, hien_thi(cu), hien_thi(moi), p["nguon"]))
                    da_sua.append(f"{ten_truong} (cũ: {hien_thi(cu)})")
                    o = ws.cell(r, cot, dt.datetime.combine(moi, dt.time()))
                    o.number_format = DINH_DANG_NGAY
                    o.fill = VANG

            if da_sua:
                ghi_chu.insert(0, "Đã sửa theo file 1: " + "; ".join(da_sua))
                thong_ke["co_sua"] += 1
            else:
                thong_ke["khong_sua"] += 1
            if cach != "đúng tên":
                ghi_chu.append(f"Cần kiểm tra: ghép theo '{cach}' với '{p['ten']}'")
                ws.cell(r, cot_ten).fill = CAM
            if p["nguon"] != DATA_CBNV["sheet"]:
                ghi_chu.append("Lấy từ sheet NGHỈ VIỆC của file 1")

            # Ngày chính thức: file 1 không có -> chỉ kiểm tra tính nhất quán
            tv_moi = p["thu_viec"] or tv2
            if ct2 and tv_moi and ct2 != tv_moi + dt.timedelta(days=SO_NGAY_THU_VIEC):
                ghi_chu.append(f"Ngày chính thức {hien_thi(ct2)} lệch quy tắc thử việc + {SO_NGAY_THU_VIEC} "
                               f"ngày ({hien_thi(tv_moi + dt.timedelta(days=SO_NGAY_THU_VIEC))}) - cần xác nhận")
                ws.cell(r, cot_ct).fill = CAM

        ws.cell(r, cot_ghi_chu, " | ".join(ghi_chu) if ghi_chu else "Khớp file 1")
        ws.cell(r, cot_ghi_chu).alignment = Alignment(wrap_text=True, vertical="top")

    # Sheet nhật ký thay đổi
    nk = wb2.create_sheet("Nhật ký thay đổi")
    nk.append(["Dòng (file 2)", "Mã nhân viên", "Trường", "Giá trị cũ (file 2)", "Giá trị mới (file 1)", "Nguồn"])
    for c in nk[1]:
        c.font = Font(bold=True)
    for dong in nhat_ky:
        nk.append(list(dong))
    for col, w in zip("ABCDEF", (14, 20, 16, 28, 28, 14)):
        nk.column_dimensions[col].width = w

    wb2.save(FILE_OUT)
    print(f"Tổng {thong_ke['tong']} nhân viên | có sửa: {thong_ke['co_sua']} | "
          f"không cần sửa: {thong_ke['khong_sua']} | không tìm thấy: {thong_ke['khong_tim_thay']} | "
          f"tổng số ô đã sửa: {len(nhat_ky)}")
    print("Đã lưu:", FILE_OUT)


if __name__ == "__main__":
    main()