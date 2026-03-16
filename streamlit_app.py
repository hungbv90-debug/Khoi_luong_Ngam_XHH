import streamlit as st
import pandas as pd
import math
import io
import re

def f3(v):
    """Format number to 3 decimal places but remove trailing zeros."""
    try:
        if v is None: return ""
        return f"{float(round(float(v), 3)):g}"
    except:
        return str(v)

# --- CẤU HÌNH TRANG LÀM VIỆC ---
st.set_page_config(page_title="Công cụ Hạ tầng Ngầm", layout="wide")

# --- CSS TÙY CHỈNH ĐỂ GỌN GIAO DIỆN ---
st.markdown("""
    <style>
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }
    [data-testid="stSidebar"] {
        padding-top: 1rem;
    }
    /* Đảm bảo bảng hiển thị đủ chữ, tự động xuống dòng */
    table {
        width: 100%;
        table-layout: auto !important;
    }
    th, td {
        white-space: normal !important;
        word-wrap: break-word !important;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# KNOWLEDGE BASE (CƠ SỞ DỮ LIỆU CHUẨN)
# ==========================================

def init_db_ket_cau():
    db = {}
    for loai in ["Asphalt", "Hè bê tông", "Đường bê tông", "TE, ĐX, GN", "Đất cấp 2", "Đất cấp 3"]:
        for so_ong in [1, 2, 3]:
            for noi in ["Bể - Bể", "Ganivo - Ganivo, Bể"]:
                key = f"{loai} {so_ong} ống ({noi})"
                if so_ong == 1:
                    wt, wb = 0.35, 0.25
                elif so_ong == 2:
                    wt, wb = 0.45, 0.35
                else:
                    wt, wb = 0.45, 0.35

                h_def = 0.91
                layers = []
                name_cat = "Cát đen đầm chặt"
                name_dat = "Đất đầm chặt K=0.95"
                if noi == "Bể - Bể":
                    if loai == "Asphalt":
                        h_def = 0.91 if so_ong < 3 else 1.05
                        layers = [ {"name": "BT nhựa hạt mịn", "h": 0.05, "type": "m2"}, {"name": "BT nhựa hạt trung", "h": 0.07, "type": "m3"}, {"name": "Đá dăm loại 1", "h": 0.18, "type": "m3"}, {"name": "Đá dăm loại 2", "h": 0.25, "type": "m3"}, {"name": name_cat, "h": "Auto", "type": "m3"} ]
                    elif loai == "Hè bê tông":
                        h_def = 0.85 if so_ong == 3 else 0.71
                        ten_bt = "Bê tông mác 250 (Hè)"
                        layers = [ {"name": ten_bt, "h": 0.10, "type": "m3"}, {"name": name_dat, "h": 0.25, "type": "m3"}, {"name": name_cat, "h": "Auto", "type": "m3"} ]
                    elif loai == "Đường bê tông":
                        h_def = 1.05 if so_ong == 3 else 0.91
                        ten_bt = "Bê tông mác 250"
                        layers = [ {"name": ten_bt, "h": 0.20, "type": "m3"}, {"name": name_dat, "h": 0.35, "type": "m3"}, {"name": name_cat, "h": "Auto", "type": "m3"} ]
                    elif loai == "TE, ĐX, GN":
                        h_def = 0.85 if so_ong == 3 else 0.71
                        layers = [ {"name": "Lát gạch terazo,BT,đá xanh + vữa", "h": 0.05, "type": "m2"}, {"name": "Bê tông M150", "h": 0.08, "type": "m3"}, {"name": name_dat, "h": 0.22, "type": "m3"}, {"name": name_cat, "h": "Auto", "type": "m3"} ]
                else:
                    if loai == "Asphalt":
                        h_def = 0.60
                        layers = [ {"name": "BT nhựa hạt mịn", "h": 0.05, "type": "m2"}, {"name": "BT nhựa hạt trung", "h": 0.07, "type": "m3"}, {"name": "Đá dăm loại 1", "h": 0.18, "type": "m3"}, {"name": "Bê tông M150", "h": 0.10, "type": "m3"}, {"name": name_cat, "h": "Auto", "type": "m3"} ]
                    elif loai == "Hè bê tông":
                        h_def = 0.60
                        layers = [ {"name": "Bê tông mác 250 (Hè)", "h": 0.10, "type": "m3"}, {"name": name_dat, "h": 0.14, "type": "m3"}, {"name": name_cat, "h": "Auto", "type": "m3"} ]
                    elif loai == "Đường bê tông":
                        h_def = 0.60
                        layers = [ {"name": "Bê tông mác 250", "h": 0.20, "type": "m3"}, {"name": name_dat, "h": 0.10, "type": "m3"}, {"name": name_cat, "h": "Auto", "type": "m3"} ]
                    elif loai == "TE, ĐX, GN":
                        h_def = 0.60
                        layers = [ {"name": "Lát gạch terazo,BT,đá xanh + vữa", "h": 0.05, "type": "m2"}, {"name": "Bê tông M150", "h": 0.08, "type": "m3"}, {"name": name_dat, "h": 0.11, "type": "m3"}, {"name": name_cat, "h": "Auto", "type": "m3"} ]

                db[key] = { "W_top": wt, "W_bot": wb, "H_def": h_def, "layers": layers }

    name_cat = "Cát đen đầm chặt"
    name_dat = "Đất đầm chặt K=0.95"
    db["Hè bê tông 4 ống (Bể - Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.85,
        "layers": [
            {"name": "Bê tông mác 250 (Hè)", "h": 0.10, "type": "m3"},
            {"name": name_dat, "h": 0.25, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["TE, ĐX, GN 4 ống (Bể - Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.85,
        "layers": [
            {"name": "Lát gạch terazo,BT,đá xanh + vữa", "h": 0.05, "type": "m2"},
            {"name": "Bê tông M150", "h": 0.08, "type": "m3"},
            {"name": name_dat, "h": 0.22, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Asphalt 4 ống (Bể - Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 1.05,
        "layers": [
            {"name": "BT nhựa hạt mịn", "h": 0.05, "type": "m2"},
            {"name": "BT nhựa hạt trung", "h": 0.07, "type": "m3"},
            {"name": "Đá dăm loại 1", "h": 0.18, "type": "m3"},
            {"name": "Đá dăm loại 2", "h": 0.25, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Asphalt 2 ống (Ganivo - Ganivo, Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.60,
        "layers": [
            {"name": "BT nhựa hạt mịn", "h": 0.05, "type": "m2"},
            {"name": "BT nhựa hạt trung", "h": 0.07, "type": "m3"},
            {"name": "Đá dăm loại 1", "h": 0.18, "type": "m3"},
            {"name": "Bê tông M150", "h": 0.10, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Đất cấp 2 1 ống (Ganivo - Ganivo, Bể)"] = {
        "W_top": 0.35, "W_bot": 0.25, "H_def": 0.60,
        "layers": [
            {"name": "Đất đầm chặt K=0.95", "h": 0.31, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Đất cấp 2 2 ống (Ganivo - Ganivo, Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.60,
        "layers": [
            {"name": "Đất đầm chặt K=0.95", "h": 0.31, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Đất cấp 2 2 ống (Bể - Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.71,
        "layers": [
            {"name": "Đất đầm chặt K=0.95", "h": 0.35, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Đất cấp 2 3 ống (Bể - Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.85,
        "layers": [
            {"name": "Đất đầm chặt K=0.95", "h": 0.35, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Đất cấp 3 1 ống (Ganivo - Ganivo, Bể)"] = {
        "W_top": 0.35, "W_bot": 0.25, "H_def": 0.60,
        "layers": [
            {"name": "Đất đầm chặt K=0.95", "h": 0.30, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Đất cấp 3 2 ống (Bể - Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.71,
        "layers": [
            {"name": "Đất đầm chặt K=0.95", "h": 0.35, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Block_KC_B1 1 ống (Ganivo - Ganivo, Bể)"] = {
        "W_top": 0.35, "W_bot": 0.25, "H_def": 0.60,
        "layers": [
            {"name": "Lát gạch block dày 6cm", "h": 0.06, "type": "m2"},
            {"name": "Đệm cát vàng dày 5cm", "h": 0.05, "type": "m3"},
            {"name": "Đệm cát vàng (XM 8%) dày 10cm", "h": 0.10, "type": "m3"},
            {"name": "Đất đầm chặt K=0.95", "h": 0.10, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Block_KC_B1 2 ống (Ganivo - Ganivo, Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.60,
        "layers": [
            {"name": "Lát gạch block dày 6cm", "h": 0.06, "type": "m2"},
            {"name": "Đệm cát vàng dày 5cm", "h": 0.05, "type": "m3"},
            {"name": "Đệm cát vàng (XM 8%) dày 10cm", "h": 0.10, "type": "m3"},
            {"name": "Đất đầm chặt K=0.95", "h": 0.10, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Block_KC_B1 2 ống (Bể - Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.71,
        "layers": [
            {"name": "Lát gạch block dày 6cm", "h": 0.06, "type": "m2"},
            {"name": "Đệm cát vàng dày 5cm", "h": 0.05, "type": "m3"},
            {"name": "Đệm cát vàng (XM 8%) dày 10cm", "h": 0.10, "type": "m3"},
            {"name": "Đất đầm chặt K=0.95", "h": 0.14, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    db["Block_KC_B1 3 ống (Bể - Bể)"] = {
        "W_top": 0.45, "W_bot": 0.35, "H_def": 0.85,
        "layers": [
            {"name": "Lát gạch block dày 6cm", "h": 0.06, "type": "m2"},
            {"name": "Đệm cát vàng dày 5cm", "h": 0.05, "type": "m3"},
            {"name": "Đệm cát vàng (XM 8%) dày 10cm", "h": 0.10, "type": "m3"},
            {"name": "Đất đầm chặt K=0.95", "h": 0.14, "type": "m3"},
            {"name": name_cat, "h": "Auto", "type": "m3"}
        ]
    }
    return db
# Force refresh if the database is old
if "db_ket_cau" not in st.session_state or "Hè bê tông 4 ống (Bể - Bể)" not in st.session_state.db_ket_cau or "TE, ĐX, GN 4 ống (Bể - Bể)" not in st.session_state.db_ket_cau or "Asphalt 4 ống (Bể - Bể)" not in st.session_state.db_ket_cau or "Asphalt 2 ống (Ganivo - Ganivo, Bể)" not in st.session_state.db_ket_cau or "Đất cấp 2 1 ống (Ganivo - Ganivo, Bể)" not in st.session_state.db_ket_cau or "Đất cấp 2 2 ống (Ganivo - Ganivo, Bể)" not in st.session_state.db_ket_cau or "Đất cấp 2 2 ống (Bể - Bể)" not in st.session_state.db_ket_cau or "Đất cấp 2 3 ống (Bể - Bể)" not in st.session_state.db_ket_cau or "Đất cấp 3 1 ống (Ganivo - Ganivo, Bể)" not in st.session_state.db_ket_cau or "Đất cấp 3 2 ống (Bể - Bể)" not in st.session_state.db_ket_cau or "Block_KC_B1 1 ống (Ganivo - Ganivo, Bể)" not in st.session_state.db_ket_cau or "Block_KC_B1 2 ống (Ganivo - Ganivo, Bể)" not in st.session_state.db_ket_cau or "Block_KC_B1 2 ống (Bể - Bể)" not in st.session_state.db_ket_cau or "Block_KC_B1 3 ống (Bể - Bể)" not in st.session_state.db_ket_cau:
    st.session_state.db_ket_cau = init_db_ket_cau()

if "tables_expanded" not in st.session_state:
    st.session_state.tables_expanded = True


# 1. THƯ VIỆN BỂ CÁP CHI TIẾT
DB_BE_SPECS = {
    "1DD": {"dai": 1.69, "rong": 1.01, "cao_day": 0.15, "wall": 0.33, "flange": 0.10, "h_min": 1.16, "h_max": 1.44},
    "1DH": {"dai": 1.516, "rong": 0.836, "cao_day": 0.10, "wall": 0.22, "flange": 0.05, "h_min": 0.91, "h_max": 1.05},
    "2VD": {"dai": 1.69, "rong": 1.51, "cao_day": 0.15, "wall": 0.33, "flange": 0.10, "h_min": 1.16, "h_max": 1.44},
    "2VH": {"dai": 1.516, "rong": 1.336, "cao_day": 0.10, "wall": 0.22, "flange": 0.05, "h_min": 0.91, "h_max": 1.19},
    "3VD": {"dai": 2.01, "rong": 1.69, "cao_day": 0.15, "wall": 0.33, "flange": 0.10, "h_min": 1.16, "h_max": 1.44},
    "3VH": {"dai": 1.836, "rong": 1.516, "cao_day": 0.10, "wall": 0.22, "flange": 0.05, "h_min": 0.91, "h_max": 1.19},
    "GH300": {"dai": 0.44, "rong": 0.44, "cao_day": 0.05, "wall": 0.11, "flange": 0.0, "h_min": 0.6, "h_max": 0.6},
    "GH400": {"dai": 0.55, "rong": 0.55, "cao_day": 0.05, "wall": 0.11, "flange": 0.0, "h_min": 0.6, "h_max": 0.6},
    "GD400": {"dai": 0.744, "rong": 0.744, "cao_day": 0.05, "wall": 0.22, "flange": 0.0, "h_min": 0.6, "h_max": 0.6},
    "GH600": {"dai": 0.724, "rong": 0.724, "cao_day": 0.05, "wall": 0.11, "flange": 0.0, "h_min": 0.61, "h_max": 0.82},
    "GD600": {"dai": 0.924, "rong": 0.924, "cao_day": 0.05, "wall": 0.22, "flange": 0.0}
}

def generate_db_be(specs):
    db = {}
    for name, s in specs.items():
        # Dọc: Lấy dai
        db[f"{name} (Dọc)"] = {
            "bi": s["dai"] + 2 * s["flange"],
            "long": s["dai"] - 2 * s["wall"]
        }
        # Ngang: Lấy rong
        db[f"{name} (Ngang)"] = {
            "bi": s["rong"] + 2 * s["flange"],
            "long": s["rong"] - 2 * s["wall"]
        }
    db["Không có"] = {"bi": 0.0, "long": 0.0}
    return db

DB_BE = generate_db_be(DB_BE_SPECS)

# 1.5. ÁNH XẠ TÊN HẠNG MỤC (Shorthand -> Official)
DISPLAY_NAME_MAP = {
    "Đá dăm loại 1": "Rải cấp phối đá dăm mặt đường đá nhựa cũ. Lớp trên 18cm",
    "Đá dăm loại 2": "Rải cấp phối đá dăm mặt đường đá nhựa cũ. Lớp dưới 25cm",
    "Lát gạch terazo,BT,đá xanh + vữa": "Hoàn trả mặt hè gạch Terazzo",
    "BT nhựa hạt mịn": "Rải thảm bê tông asphan bảo vệ mặt đường. Hạt mịn dày 5cm",
    "Bê tông mác 250": "Bê tông mặt đường, đá 1x2 - Chiều dày mặt đường ≤25cm, vữa BT M250",
    "Bê tông mác 250 (Hè)": "Bê tông mặt đường, đá 1x2 - Chiều dày mặt đường ≤10cm, vữa BT M250",
    "Bê tông M150": "Hoàn trả bê tông nền, đá 1x2, vữa BT M150 (hè lát gạch, đá, Bê tông bảo vệ ống đưới đường nhựa Asphan)",
    "Đất đầm chặt K=0.95": "Đắp đất nền móng công trình , độ chặt yêu cầu K=0,95",
    "Cát đen đầm chặt": "Phân rải và đầm nén cát tuyến ống dẫn cáp thông tin. Đầm bằng thủ công"
}

# 2. THƯ VIỆN KẾT CẤU RÃNH (Dùng làm mẫu khởi tạo)
DB_KET_CAU = st.session_state.db_ket_cau

def validate_be_row(row):
    missing = []
    # Các cột bắt buộc phải có giá trị
    required = ["Kết cấu bể/ga", "Cấp đất", "Vị trí bể", "Loại bể", "Sâu bể (Đo)"]
    for col in required:
        val = row.get(col)
        if pd.isna(val) or str(val).strip() == "" or (col == "Sâu bể (Đo)" and val == 0):
            missing.append(col)
    if missing:
        return f"Thiếu: {', '.join(missing)}"

    # Kiểm tra Sâu đo so với Sâu thiết kế (Sâu tối đa - Cao đáy)
    loai_be = row.get("Loại bể")
    if loai_be in DB_BE_SPECS:
        spec = DB_BE_SPECS[loai_be]
        h_max = spec.get("h_max")
        cao_day = spec.get("cao_day", 0)
        if h_max is not None:
            try:
                val_sau = float(row.get("Sâu bể (Đo)", 0))
                h_max_thuc = round(h_max - cao_day, 3)
                if val_sau > h_max_thuc + 0.001:
                    return f"Sâu đo ({val_sau}m) > Sâu tối đa cho phép ({h_max_thuc}m)"
            except:
                pass
    return ""

# Helper: Chuẩn hóa tên cột linh hoạt (Fuzzy Mapping)
def normalize_cols(df, target_cols):
    mapping = {
        "stt": "STT", "kết cấu": "Kết cấu rãnh", "cấp đất": "Cấp đất",
        "bể đầu": "Bể đầu", "bể cuối": "Bể cuối", "dài tâm": "Dài tâm-tâm",
        "trùng": "Trùng rãnh", "loại bể đầu": "Loại bể đầu", "chiều đặt": "Chiều đặt",
        "loại bể cuối": "Loại bể cuối", "chiều đặt.1": "Chiều đặt.1", "chiều đặt cuối": "Chiều đặt.1",
        "số ống": "Số ống tầng 1", "loại ống": "Loại ống tầng 1", "độ sâu": "Độ sâu rãnh",
        "số tầng": "Số tầng ống", "số ống tầng 2": "Số ống tầng 2", "loại ống tầng 2": "Loại ống tầng 2",
        "kiểu kết nối": "Kiểu kết nối", "kết nối": "Kiểu kết nối",
        "vị trí": "Vị trí bể", "sâu bể": "Sâu bể (Đo)"
    }
    new_names = {}
    for col in df.columns:
        c_low = str(col).lower().strip()
        for key, target in mapping.items():
            if key in c_low and target in target_cols:
                if target not in new_names.values():
                    new_names[col] = target
                break
    return df.rename(columns=new_names)

# --- KHỞI TẠO CỘT TIÊU CHUẨN THEO FILE EXCEL ---
# --- HELPER MAPPING FUNCTIONS FOR IMPORT ---
def map_trung_val(val):
    if pd.isna(val) or str(val).strip() == "": return "Không" # Default if empty
    v = str(val).strip().lower()
    if "trùng" in v or "trung" in v or v in ["c", "x", "có", "co", "1", "yes", "true"]: return "Có"
    if v in ["k", "không", "khong", "0", "no", "false"]: return "Không"
    return "Không" # Catch-all default

def map_pipe_type(val):
    if pd.isna(val) or str(val).strip() == "": return None
    v = str(val).strip().lower()
    if "pvc61" in v: return "D61"
    if "pvc" in v: return "D110x5.5"
    if "sb" in v: return "D110x6.8"
    return val # Keep original if no match

def map_kc_keyword(val):
    if pd.isna(val) or str(val).strip() == "": return None
    v = str(val).strip().upper()
    if "ASPHALT" in v or "NHỰA" in v or "AL" in v: return "AL"
    if "TE" in v: return "TE"
    if "ĐX" in v: return "ĐX"
    if "GN" in v: return "GN"
    if "GẠCH" in v or "TER" in v: return "TE"
    if "ĐƯỜNG" in v or "ĐBT" in v or "BTXM" in v or ("BÊ TÔNG" in v and "HÈ" not in v): return "ĐBT"
    if "HÈ" in v or "HBT" in v: return "HBT"
    if "ĐẤT CẤP 2" in v or "CẤP 2" in v: return "Đất cấp 2"
    if "ĐẤT CẤP 3" in v or "CẤP 3" in v: return "Đất cấp 3"
    if "BLOCK" in v or "B1" in v: return "Block_KC_B1"
    return v # Giữ nguyên để validate sau

def map_cap_dat_val(v):
    if pd.isna(v): return None
    sv = str(v).strip().upper()
    if sv in ["NAN", "NONE", ""]: return None
    if "2" in sv or "II" == sv or "II" in sv.split(): return 2
    if "3" in sv or "III" == sv or "III" in sv.split(): return 3
    return None

TEMPLATE_COLUMNS = [
    "STT", "Kết cấu rãnh", "Cấp đất", "Bể đầu", "Bể cuối", "Dài tâm-tâm", "Trùng rãnh",
    "Loại bể đầu", "Chiều đặt", "Loại bể cuối", "Chiều đặt.1",
    "Số ống tầng 1", "Loại ống tầng 1", "Độ sâu rãnh", "Số tầng ống", "Số ống tầng 2", "Loại ống tầng 2",
    "Kiểu kết nối"
]
WELL_IMPORT_COLUMNS = ["STT", "Kết cấu bể/ga", "Cấp đất", "Vị trí bể", "Loại bể", "Sâu bể (Đo)"]

# Tự động lấy danh sách tên Bể từ DB_BE
WELL_NAMES_BASIC = sorted(list(set([k.split(" (")[0] for k in DB_BE.keys() if " (" in k]))) + ["Không có"]
WELL_NAMES_END = WELL_NAMES_BASIC + ["Cột", "Tường"]
WELL_NAMES = WELL_NAMES_BASIC

RAW_KET_CAU = ["AL", "HBT", "TE", "ĐX", "GN", "ĐBT", "Đất cấp 2", "Đất cấp 3", "Block_KC_B1"]
DATA_CAP_DAT = [2, 3]
DATA_LOAI_ONG = [
    "D110x5.5", "D110x6.8", "D61", "D32", "Không ống",
    "D110x5.5 + D110x6.8", "D110x5.5 + D61", "D110x5.5 + D32",
    "D110x6.8 + D61", "D110x6.8 + D32", "D61 + D32"
]
def clean_excel_value(val):
    if pd.isna(val) or val == "":
        return ""
    # Remove brackets, dropdown arrows (▼), and extra spaces
    val = str(val).replace("[", "").replace("]", "").replace("▼", "").strip()
    return val

def map_ket_cau(raw_str, so_ong, kieu_ket_noi):
    raw = str(raw_str).upper()
    ong_str = f"{so_ong} ống" if so_ong in [1, 2, 3, 4] else "1 ống"

    if raw == "AL": loai = "Asphalt"
    elif raw == "HBT": loai = "Hè bê tông"
    elif raw == "ĐBT": loai = "Đường bê tông"
    elif raw in ["TE", "ĐX", "GN"]: loai = "TE, ĐX, GN"
    elif raw == "ĐẤT CẤP 3": loai = "Đất cấp 3"
    elif raw == "ĐẤT CẤP 2": loai = "Đất cấp 2"
    elif raw == "BLOCK_KC_B1": loai = "Block_KC_B1"
    else: loai = f"CHƯA BIẾT ({raw})"

    s_kieu = str(kieu_ket_noi).strip().upper()
    if "GANIVO" in s_kieu or "GA" in s_kieu:
        noi_tu = "Ganivo - Ganivo, Bể"
    else:
        noi_tu = "Bể - Bể"

    return f"{loai} {ong_str} ({noi_tu})"

def validate_row(row, db):
    row_err = []
    # 1. Các cột bắt buộc
    kc_ranh = row.get("Kết cấu rãnh")
    if pd.isna(kc_ranh) or str(kc_ranh).strip() == "":
        row_err.append("Thiếu Kết cấu rãnh")
    elif kc_ranh not in RAW_KET_CAU:
        row_err.append(f"Kết cấu '{kc_ranh}' không hợp lệ")

    if pd.isna(row.get("Cấp đất")): row_err.append("Thiếu Cấp đất")
    if pd.isna(row.get("Trùng rãnh")): row_err.append("Thiếu Trùng rãnh")
    if pd.isna(row.get("Kiểu kết nối")): row_err.append("Thiếu Kiểu kết nối")

    # Bổ sung cảnh báo theo yêu cầu: Dài tâm - tâm, Số ống tầng 1, Loại ống tầng 1, Độ sâu rãnh
    dai_tam = row.get("Dài tâm-tâm")
    if pd.isna(dai_tam) or str(dai_tam).strip() == "":
        row_err.append("Thiếu Dài tâm - tâm")
    else:
        try:
            float(dai_tam)
        except:
            row_err.append("Dài tâm - tâm không phải là số")

    if pd.isna(row.get("Số ống tầng 1")) or str(row.get("Số ống tầng 1")).strip() == "":
        row_err.append("Thiếu Số ống tầng 1")

    if pd.isna(row.get("Loại ống tầng 1")) or str(row.get("Loại ống tầng 1")).strip() == "":
        row_err.append("Thiếu Loại ống tầng 1")

    # Skip depth validation if 'trùng rãnh'
    is_trung_val = str(row.get("Trùng rãnh", "")).lower()
    is_trung_row = "có" in is_trung_val or "co" in is_trung_val

    if not is_trung_row:
        if pd.isna(row.get("Độ sâu rãnh")) or str(row.get("Độ sâu rãnh")).strip() == "":
            row_err.append("Thiếu Độ sâu rãnh")

    # 2. Kiểm tra thư viện kết cấu
    kieu_kn = row.get("Kiểu kết nối")
    if not pd.isna(kc_ranh) and kc_ranh != "" and not pd.isna(kieu_kn) and kieu_kn != "":
        try:
            # Handle numeric conversion safely
            s1 = row.get("Số ống tầng 1", 0)
            s2 = row.get("Số ống tầng 2", 0)

            def to_int(v):
                try:
                    if pd.isna(v): return 0
                    return int(float(v))
                except: return 0

            s1_val = to_int(s1)
            s2_val = to_int(s2)

            if s1_val > 2: row_err.append("Số ống tầng 1 tối đa là 2")
            if s2_val > 2: row_err.append("Số ống tầng 2 tối đa là 2")

            # Tổng số ống để chọn mẫu kết cấu (1, 2, 3, 4 ống)
            total_pipes = s1_val + s2_val
            if total_pipes == 0: total_pipes = 1

            kc_key = map_ket_cau(kc_ranh, total_pipes, kieu_kn)

            if kc_key in db:
                db_item = db[kc_key]
                if not db_item.get("layers") or len(db_item.get("layers")) == 0:
                    row_err.append(f"Kết cấu {kc_key} chưa khai báo lớp vật liệu")

                h_def = db_item.get("H_def", 0.91)
                try:
                    h_thuc_val = row.get("Độ sâu rãnh")
                    if not pd.isna(h_thuc_val):
                        h_thuc = float(h_thuc_val)
                        if h_thuc > h_def + 0.001:
                            row_err.append(f"H thực ({h_thuc}) > H thiết kế ({h_def})")
                except: pass
            else:
                row_err.append(f"Không tìm thấy kết cấu {kc_key} trong thư viện")
        except Exception as e:
            row_err.append(f"Lỗi logic kiểm tra: {str(e)}")

    # 3. Kiểm tra Loại bể và Chiều đặt
    def is_special(val):
        if pd.isna(val): return False
        v = str(val).strip().lower()
        return any(x in v for x in ["tuong", "tường", "cot", "cột"])

    b1, c1 = row.get("Loại bể đầu"), row.get("Chiều đặt")
    if not is_special(b1):
        if (not pd.isna(b1) and b1 != "" and b1 != "Không có") and (pd.isna(c1) or c1 == ""):
            row_err.append("Thiếu Chiều đặt đầu")
        if (pd.isna(b1) or b1 == "" or b1 == "Không có") and (not pd.isna(c1) and c1 != ""):
            row_err.append("Thừa Chiều đặt đầu")

    b2, c2 = row.get("Loại bể cuối"), row.get("Chiều đặt.1")
    if not is_special(b2):
        if (not pd.isna(b2) and b2 != "" and b2 != "Không có") and (pd.isna(c2) or c2 == ""):
            row_err.append("Thiếu Chiều đặt cuối")
        if (pd.isna(b2) or b2 == "" or b2 == "Không có") and (not pd.isna(c2) and c2 != ""):
            row_err.append("Thừa Chiều đặt cuối")

    return ", ".join(row_err) if row_err else ""

# Hàm tạo Template rỗng
def get_template_excel():
    df_template = pd.DataFrame(columns=TEMPLATE_COLUMNS)
    df_template.loc[0] = [1, "AL", 3, "B1", "B3", 45.5, "Có", "1DD", "Dọc", "2VDH", "Ngang", 2, "D110x6.8", 0.71, 1, 0, "Không ống", "Bể - Bể"]
    df_template.loc[1] = [2, "HBT", 3, "B3", "G2", 15.0, "Không", "2VDH", "Ngang", "GH400", "Dọc", 1, "D61", 0.6, 1, 0, "Không ống", "Ganivo - Ganivo, Bể"]

    df_be_template = pd.DataFrame(columns=WELL_IMPORT_COLUMNS)
    df_be_template.loc[0] = [1, "AL", 3, "GA1", "1DD", 1.2]

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df_template.to_excel(writer, index=False, sheet_name='Data_Nhap_Lieu')
        df_be_template.to_excel(writer, index=False, sheet_name='Data_Be_Ga')

        workbook  = writer.book

        # --- Sheet 1: Data_Nhap_Lieu ---
        ws1 = writer.sheets['Data_Nhap_Lieu']
        # Tạo sheet ẩn để lưu các danh sách có dấu phẩy (Tránh Excel tự tách dòng)
        settings_sheet = workbook.add_worksheet('_Settings')
        settings_sheet.hide()
        conn_types = ["Bể - Bể", "Ganivo - Ganivo, Bể"]
        for row_idx, val in enumerate(conn_types):
            settings_sheet.write(row_idx, 0, val)

        ws1.data_validation('B2:B1000', {'validate': 'list', 'source': RAW_KET_CAU})
        ws1.data_validation('C2:C1000', {'validate': 'list', 'source': DATA_CAP_DAT})
        ws1.data_validation('G2:G1000', {'validate': 'list', 'source': ['Có', 'Không']})
        ws1.data_validation('H2:H1000', {'validate': 'list', 'source': WELL_NAMES})
        ws1.data_validation('I2:I1000', {'validate': 'list', 'source': ['Dọc', 'Ngang']})
        ws1.data_validation('J2:J1000', {'validate': 'list', 'source': WELL_NAMES})
        ws1.data_validation('K2:K1000', {'validate': 'list', 'source': ['Dọc', 'Ngang']})
        ws1.data_validation('L2:L1000', {'validate': 'list', 'source': [1, 2]})
        ws1.data_validation('M2:M1000', {'validate': 'list', 'source': DATA_LOAI_ONG})
        ws1.data_validation('O2:O1000', {'validate': 'list', 'source': [1, 2]})
        ws1.data_validation('P2:P1000', {'validate': 'list', 'source': [1, 2]})
        ws1.data_validation('Q2:Q1000', {'validate': 'list', 'source': DATA_LOAI_ONG})
        ws1.data_validation('R2:R1000', {'validate': 'list', 'source': '=_Settings!$A$1:$A$2'})

        ws1.set_column('B:C', 15)
        ws1.set_column('D:E', 12)
        ws1.set_column('F:Q', 15)
        ws1.set_column('R:R', 20)

        # --- Sheet 2: Data_Be_Ga ---
        ws2 = writer.sheets['Data_Be_Ga']
        ws2.data_validation('B2:B1000', {'validate': 'list', 'source': RAW_KET_CAU})
        ws2.data_validation('C2:C1000', {'validate': 'list', 'source': DATA_CAP_DAT})
        ws2.data_validation('E2:E1000', {'validate': 'list', 'source': WELL_NAMES})

        ws2.set_column('B:F', 20)

    return output.getvalue()

def get_db_export_excel():
    # 1. Sheet Kết cấu rãnh
    rows_kc = []
    # Sắp xếp các phím của db_ket_cau theo thứ tự bảng chữ cái
    sorted_keys = sorted(st.session_state.db_ket_cau.keys())
    for name in sorted_keys:
        data = st.session_state.db_ket_cau[name]
        for i, l in enumerate(data['layers']):
            rows_kc.append({
                "Tên kết cấu": name if i == 0 else "",
                "Rộng miệng (m)": data['W_top'] if i == 0 else "",
                "Rộng đáy (m)": data['W_bot'] if i == 0 else "",
                "Sâu mặc định (m)": data['H_def'] if i == 0 else "",
                "Thứ tự lớp": i + 1,
                "Tên lớp vật liệu": l['name'],
                "Chiều dày (h)": l['h'],
                "Đơn vị": l['type']
            })
    df_kc = pd.DataFrame(rows_kc)

    # 2. Sheet Bể cáp
    rows_be = []
    be_data_map = {}
    for k, v in DB_BE.items():
        if k == "Không có": continue
        loai_be = k.split(" (")[0]
        huong = "Dọc" if "Dọc" in k else "Ngang"
        if loai_be not in be_data_map:
            spec = DB_BE_SPECS.get(loai_be, {})
            be_data_map[loai_be] = {
                "Tên Bể/Ga": loai_be,
                "Dài bể": spec.get('dai', 0),
                "Rộng bể": spec.get('rong', 0),
                "Cao đáy bể": spec.get('cao_day', 0)
            }
        be_data_map[loai_be][f"{huong} (Phủ bì)"] = v['bi']
        be_data_map[loai_be][f"{huong} (Lòng)"] = v['long']
    df_be = pd.DataFrame(list(be_data_map.values()))

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df_kc.to_excel(writer, index=False, sheet_name='DS_Ket_Cau_Ranh')
        df_be.to_excel(writer, index=False, sheet_name='DS_Be_Cap')

        # Format
        workbook = writer.book
        for sheet_name in ['DS_Ket_Cau_Ranh', 'DS_Be_Cap']:
            ws = writer.sheets[sheet_name]
            if sheet_name == 'DS_Ket_Cau_Ranh':
                ws.set_column('A:A', 40) # Tên kết cấu
                ws.set_column('B:D', 15) # Rộng, Sâu
                ws.set_column('E:E', 10) # Thứ tự lớp
                ws.set_column('F:F', 50) # Tên lớp
                ws.set_column('G:H', 12) # Dày, Đơn vị
            else:
                ws.set_column('A:A', 30)
                ws.set_column('B:E', 15)

    return output.getvalue()

def render_dynamic_svg(kc_name):
    if kc_name not in st.session_state.db_ket_cau:
        return ""
    data = st.session_state.db_ket_cau[kc_name]
    w_t = float(data.get("W_top", 0.35)) * 1000
    w_b = float(data.get("W_bot", 0.25)) * 1000
    h_def = float(data.get("H_def", 0.91))

    layers = data.get("layers", [])

    t_fixed_px = sum([float(l["h"])*1000 for l in layers if str(l["h"]).lower() != "auto" and str(l["h"]).strip() != ""])
    h_cat_min_val = (0.22 if ("3 ống" in kc_name or "4 ống" in kc_name) else 0.11) + 0.1
    h_min_px = t_fixed_px + h_cat_min_val * 1000
    h_def_px = h_def * 1000

    viz_h = []
    if h_def_px >= h_min_px:
        for l in layers:
            if str(l["h"]).lower() == "auto":
                h_layer = h_def_px - t_fixed_px
                viz_h.append(h_layer)
            else:
                viz_h.append(float(l["h"]) * 1000)
    else:
        h_cat_actual_px = h_cat_min_val * 1000 if h_def_px >= h_cat_min_val * 1000 else h_def_px
        remaining_h_px = max(0.0, h_def_px - h_cat_actual_px)
        for l in layers:
            if str(l["h"]).lower() == "auto":
                viz_h.append(h_cat_actual_px)
            else:
                h_req_px = float(l["h"]) * 1000
                h_alloc_px = min(h_req_px, remaining_h_px)
                remaining_h_px -= h_alloc_px
                viz_h.append(h_alloc_px)

    t_h = sum(viz_h)
    v_w, v_h = 1900, int(t_h + 250)
    cx, sy = 350, 60
    svg = f'<svg viewBox="-600 -10 {v_w} {v_h}" style="background-color:transparent;width:100%;height:auto;max-height:800px;margin:auto;display:block;" xmlns="http://www.w3.org/2000/svg">'
    svg += """
      <defs>
        <pattern id="p-min" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="#444"/><circle cx="2" cy="2" r="0.5" fill="#666"/></pattern>
        <pattern id="p-trung" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#333"/><circle cx="4" cy="4" r="1.5" fill="#555"/></pattern>
        <pattern id="p-da" width="15" height="15" patternUnits="userSpaceOnUse"><rect width="15" height="15" fill="#222"/><polygon points="7.5,2 12,12 3,12" fill="none" stroke="#888" stroke-width="0.5"/></pattern>
        <pattern id="p-bt" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#222"/><circle cx="2" cy="2" r="1.5" fill="#fff" fill-opacity="0.3"/></pattern>
        <pattern id="p-cat" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#111"/><circle cx="3" cy="3" r="1" fill="#444"/><circle cx="8" cy="7" r="1" fill="#555"/></pattern>
        <pattern id="p-dat" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#000033"/><circle cx="5" cy="5" r="1" fill="#0000ff" fill-opacity="0.6"/></pattern>
        <pattern id="p-gach" width="15" height="15" patternUnits="userSpaceOnUse"><rect width="15" height="15" fill="#222"/><path d="M 0,7.5 L 15,7.5 M 7.5,0 L 7.5,15" stroke="#ccc" stroke-width="1.5" fill="none"/></pattern>
        <pattern id="p-vua" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#1a1a1a"/><circle cx="2" cy="2" r="1.5" fill="#555"/></pattern>
        <marker id="arr" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="white" /></marker>
      </defs>
      <style>text { font-family: sans-serif; fill: white; font-weight: bold; } .dim { font-size: 32px; text-anchor: middle; } .lbl { font-size: 28px; text-anchor: end; } .line-dim { stroke: white; stroke-width: 2; } .title-svg { font-size: 36px; font-weight: bold; text-anchor: middle; fill: #ffd700; }</style>
    """
    cy = sy
    for i, lyr in enumerate(layers):
        ph = viz_h[i]
        gw = lambda y: w_t - (w_t - w_b) * ((y - sy) / t_h if t_h > 0 else 0)
        w1, w2 = gw(cy), gw(cy + ph)
        x1l, x1r, x2l, x2r = cx-w1/2, cx+w1/2, cx-w2/2, cx+w2/2
        p = "p-cat"; n = lyr["name"].lower()
        if "nhựa" in n: p = "p-min" if "mịn" in n else "p-trung"
        elif "đá dăm" in n: p = "p-da"
        elif "bê tông" in n: p = "p-bt"
        elif "đất" in n: p = "p-dat"
        elif "gạch" in n or "terrazo" in n: p = "p-gach"
        elif "vữa" in n: p = "p-vua"
        svg += f'<polygon points="{x1l},{cy} {x1r},{cy} {x2r},{cy+ph} {x2l},{cy+ph}" fill="url(#{p})" stroke="white" stroke-width="1.5" />'
        ly_pos = cy + ph/2

        # Word wrap text logic
        text_lines = []
        words = lyr["name"].split()
        curr_line = ""
        for w in words:
            if len(curr_line) + len(w) > 35:
                text_lines.append(curr_line.strip())
                curr_line = w + " "
            else:
                curr_line += w + " "
        if curr_line: text_lines.append(curr_line.strip())

        svg += f'<text x="-80" y="{ly_pos - (len(text_lines)-1)*15}" class="lbl" dominant-baseline="middle">'
        for idx, line in enumerate(text_lines):
            dy = 30 if idx > 0 else 0
            svg += f'<tspan x="-80" dy="{dy}">{line}</tspan>'
        svg += '</text>'

        svg += f'<polyline points="-580,{ly_pos} -30,{ly_pos} {x1l-10},{ly_pos}" fill="none" stroke="white" stroke-dasharray="4" marker-end="url(#arr)" />'
        svg += f'<line x1="{cx+w_t/2+40}" y1="{cy}" x2="{cx+w_t/2+40}" y2="{cy+ph}" stroke="white" stroke-width="2" />'
        try: ht_val = "Auto" if lyr["h"] == "Auto" else int(float(lyr["h"])*1000)
        except: ht_val = 0
        svg += f'<text x="{cx+w_t/2+70}" y="{ly_pos}" dominant-baseline="middle" text-anchor="start" font-size="28" font-weight="bold">{ht_val}</text>'
        svg += f'<line x1="{cx+w_t/2+30}" y1="{cy}" x2="{cx+w_t/2+50}" y2="{cy}" stroke="white" stroke-width="2" />'
        cy += ph
    svg += f'<line x1="{cx+w_t/2+30}" y1="{cy}" x2="{cx+w_t/2+50}" y2="{cy}" stroke="white" stroke-width="2" />'
    svg += f'<line x1="{cx-w_t/2}" y1="20" x2="{cx+w_t/2}" y2="20" class="line-dim" /><text x="{cx}" y="15" class="dim">{int(w_t)}</text>'
    svg += f'<line x1="{cx-w_b/2}" y1="{cy+30}" x2="{cx+w_b/2}" y2="{cy+30}" class="line-dim" /><text x="{cx}" y="{cy+60}" class="dim">{int(w_b)}</text>'
    # Tính tổng chiều sâu thật
    has_auto = any(str(l["h"]).lower() == "auto" for l in layers)
    s_text_sub = f"Tổng sâu (H) mặc định = {int(h_def*1000)}" if has_auto else f"Tổng sâu (H) = {int(t_fixed_px)}"

    # Text dưới rộng đáy
    svg += f'<text x="{cx}" y="{cy+100}" class="dim" style="fill:#00ff00; font-weight:bold;">{s_text_sub}</text>'
    # Trục kích thước tổng chiều sâu bên phải
    svg += f'<line x1="{cx+w_t/2+140}" y1="{sy}" x2="{cx+w_t/2+140}" y2="{cy}" stroke="white" stroke-width="2" />'
    svg += f'<line x1="{cx+w_t/2+120}" y1="{sy}" x2="{cx+w_t/2+160}" y2="{sy}" stroke="white" stroke-width="2" />'
    svg += f'<line x1="{cx+w_t/2+120}" y1="{cy}" x2="{cx+w_t/2+160}" y2="{cy}" stroke="white" stroke-width="2" />'
    svg += f'<text x="{cx+w_t/2+180}" y="{sy + (cy-sy)/2}" dominant-baseline="middle" text-anchor="start" fill="#00ff00" font-size="32" font-weight="bold">{s_text_sub}</text>'
    np_val = 4 if "4 ống" in kc_name else (3 if "3 ống" in kc_name else (2 if "2 ống" in kc_name else 1))
    py_bot = cy - 100
    if np_val == 1:
        svg += f'<circle cx="{cx}" cy="{py_bot}" r="55" fill="#111" stroke="red" stroke-width="4"/><circle cx="{cx}" cy="{py_bot}" r="51" fill="none" stroke="cyan" stroke-width="2"/>'
    elif np_val == 2:
        svg += f'<circle cx="{cx-70}" cy="{py_bot}" r="55" fill="#111" stroke="red" stroke-width="4"/><circle cx="{cx+70}" cy="{py_bot}" r="55" fill="#111" stroke="red" stroke-width="4"/>'
    elif np_val == 3:
        py_top = py_bot - 95
        svg += f'<circle cx="{cx-55}" cy="{py_bot}" r="55" fill="#111" stroke="red" stroke-width="4"/>'
        svg += f'<circle cx="{cx+55}" cy="{py_bot}" r="55" fill="#111" stroke="red" stroke-width="4"/>'
        svg += f'<circle cx="{cx}" cy="{py_top}" r="55" fill="#111" stroke="red" stroke-width="4"/>'
    else:
        py_top = py_bot - 110
        svg += f'<circle cx="{cx-60}" cy="{py_bot}" r="55" fill="#111" stroke="red" stroke-width="4"/>'
        svg += f'<circle cx="{cx+60}" cy="{py_bot}" r="55" fill="#111" stroke="red" stroke-width="4"/>'
        svg += f'<circle cx="{cx-60}" cy="{py_top}" r="55" fill="#111" stroke="red" stroke-width="4"/>'
        svg += f'<circle cx="{cx+60}" cy="{py_top}" r="55" fill="#111" stroke="red" stroke-width="4"/>'
    svg += f'<text x="{cx}" y="{cy+150}" class="title-svg">{kc_name.upper()}</text></svg>'
    return svg


def aggregate_dims(series):
    valid = [str(x).strip() for x in series if str(x).strip() and str(x).strip() != "-"]
    unique_valid = []
    for v in valid:
        if v not in unique_valid:
            unique_valid.append(v)
    if not unique_valid: return "-"
    return ", ".join(unique_valid)

def aggregate_notes(notes):
    if notes is None or len(notes) == 0: return "-"

    # 1. SPECIAL CASE: VẬN CHUYỂN (Sum X + Y - Z)
    total_v_dao, total_v_pha, total_v_lap = 0.0, 0.0, 0.0
    has_vc_notes = False

    # Group by divisor (e.g., / 100)
    groups = {} # div -> list of content strings
    other_texts = []

    for n in notes:
        n = str(n).strip()
        if not n or n.lower() == "nan": continue

        # 1.1 Khối lượng vận chuyển đặc biệt
        m_vc = re.match(r'^([\d\.]+)\s*\+\s*([\d\.]+)\s*\-\s*([\d\.]+)$', n)
        if m_vc:
            v1, v2, v3 = map(float, m_vc.groups())
            total_v_dao += v1
            total_v_pha += v2
            total_v_lap += v3
            has_vc_notes = True
            continue

        # 1.2 Phân loại hạng mục có mẫu số (Định mức 100m, 100m3, 10m...)
        m_div = re.match(r'^(.+)\s*/\s*(100|10)$', n)
        if m_div:
            content, div = m_div.groups()
            content = content.strip()
            # Bóc lớp ngoặc đơn nếu có (X * Y) / 100 -> X * Y
            if content.startswith('(') and content.endswith(')'):
                content = content[1:-1].strip()
            groups.setdefault(div, []).append(content)
        else:
            # Phân biệt công thức toán và văn bản
            if re.search(r'[\d\*\+\/\-\(\)]', n):
                groups.setdefault(None, []).append(n)
            else:
                other_texts.append(n)

    def split_factors(s):
        """Split string by * or x outside parentheses."""
        factors = []
        curr = ""
        depth = 0
        for char in s:
            if char == '(': depth += 1
            elif char == ')': depth -= 1
            if char in ['*', 'x'] and depth == 0:
                factors.append(curr.strip())
                curr = ""
            else:
                curr += char
        if curr.strip():
            factors.append(curr.strip())
        return factors

    def merge_expr_list(exprs):
        """Tối ưu hóa: A*B*C + A*D*C -> A*(B+D)*C bằng cách dùng Grouping."""
        if len(exprs) <= 0: return []
        
        # Tiền xử lý: Tách các thừa số
        factor_items = [split_factors(e) for e in exprs]
        
        # Chỉ gộp các biểu thức có cùng số lượng thừa số
        by_len = {}
        for f in factor_items:
            by_len.setdefault(len(f), []).append(f)
            
        final_list = []
        for length, items in by_len.items():
            if length <= 1:
                final_list.extend([" * ".join(it) for it in items])
                continue
            
            # Thử gộp tại từng vị trí thừa số
            current_tier = items
            for pos in range(length):
                new_tier = []
                groups = {}
                for it in current_tier:
                    key = tuple(it[:pos] + it[pos+1:])
                    groups.setdefault(key, []).append(it[pos])
                
                for key, vals in groups.items():
                    if len(vals) > 1:
                        cleaned = [v[1:-1] if v.startswith('(') and v.endswith(')') else v for v in vals]
                        merged_val = f"({' + '.join(cleaned)})"
                        new_item = list(key)
                        new_item.insert(pos, merged_val)
                        new_tier.append(new_item)
                    else:
                        new_item = list(key)
                        new_item.insert(pos, vals[0])
                        new_tier.append(new_item)
                current_tier = new_tier
            
            for it in current_tier:
                # Tối ưu: Loại bỏ thừa số '1' nếu có nhiều hơn 1 thừa số
                filtered_it = [f for f in it if f not in ["1", "1.0", "1.00", "1.000"]]
                if not filtered_it: # Trường hợp tất cả đều là 1
                    final_list.append("1")
                else:
                    final_list.append(" * ".join(filtered_it))
        
        return final_list

    res_parts = []

    # 2. XỬ LÝ KẾT QUẢ GỘP
    if has_vc_notes:
        res_parts.append(f"{total_v_dao:g} + {total_v_pha:g} - {total_v_lap:g}")

    # Sort: No-divisor first, then decreasing divisors
    sorted_divs = sorted(groups.keys(), key=lambda x: (x is not None, x), reverse=True)
    for div in sorted_divs:
        contents = groups[div]
        merged = merge_expr_list(contents)
        
        # Tối ưu cuối cùng: Loại bỏ "1 * " khỏi các chuỗi đã gộp (xử lý cả đầu chuỗi, sau dấu ngoặc, sau dấu + -)
        def clean_ones(s):
            # 1 * ở đầu hoặc sau (+, -, *, (, /)
            s = re.sub(r'(^|(?<=[+\-*/(\s]))1\s*\*|(?<=\*)\s*1(?=[+\-*/)\s]|$)', '', s)
            # Dọn dẹp các dấu * thừa do xóa số 1 (ví dụ: " * 5" thành "5")
            s = re.sub(r'^\s*\*|\*\s*$', '', s)
            s = re.sub(r'\*\s*\*', '*', s)
            return s.strip()
            
        merged = [clean_ones(m) for m in merged]
        
        joined_content = " + ".join(merged)
        if len(merged) > 1:
            joined_content = f"({joined_content})"

        if div:
            res_parts.append(f"{joined_content} / {div}")
        else:
            res_parts.append(joined_content)

    res_parts.extend(other_texts)

    # Final join
    final_str = " + ".join(res_parts)
    # Cleanup: (A) -> A if it's the only thing
    if final_str.startswith('(') and final_str.endswith(')') and final_str.count('(') == 1:
        final_str = final_str[1:-1]
        
    final_str = final_str.replace(" + -", " -").replace("+ -", "-")

    return final_str if final_str else "-"

def create_grouped_report(all_items):
    if not all_items: return pd.DataFrame()
    df = pd.DataFrame(all_items)

    grouped = df.groupby(['Nhóm', 'Hạng mục', 'ĐVT'], as_index=False).agg({
        'Khối lượng': 'sum',
        'Diễn giải': aggregate_notes
    })

    # Sort order preference
    custom_order = ['0. Vật tư', '1. Phá dỡ nền tuyến', '2. Thi công nền tuyến', '3. Thi công bể', '4. Công việc khác']
    grouped['Nhóm'] = pd.Categorical(grouped['Nhóm'], categories=custom_order, ordered=True)

    item_order = [
        # Nhóm 1: Phá dỡ
        "Cắt mặt hè các loại",
        "Cắt mặt đường (BTXM 20cm, Asphalt)",
        "Phá dỡ nền hè các loại (Gạch giả đá,Terazzo, đá xanh, hạ long, Ceramic)",
        "Phá dỡ nền hè gạch Block bằng thủ công",
        "Phá dỡ kết cấu bê tông không cốt thép bằng búa căn",
        "Phá dỡ kết cấu mặt đường bê tông Asphalt",
        "Đào đất rãnh cáp đặt ống, bệ POP, Giá đỡ hộp. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp II",
        "Đào đất rãnh cáp đặt ống. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp III",
        "Đào đất rãnh cáp, hố ga, hố trồng cột. Chiều rộng rãnh đào <=3m, sâu <=2m. Đất cấp III",

        # Nhóm 2: Thi công nền
        "Lắp ống dẫn cáp, loại ống PVC F <= 60 mm, nong một đầu . Số ống tổ hợp <= 3",
        "Lắp ống dẫn cáp, loại ống PVC F <= 114 mm, nong một đầu . Số ống tổ hợp <= 3",
        "Phân rải và đầm nén cát tuyến ống dẫn cáp thông tin. Đầm bằng thủ công",
        "Đắp đất nền móng công trình , độ chặt yêu cầu K=0,95",

        # Nhóm 3: Thi công bể
        "Đắp đất xung quanh thành bể, xung quanh tủ POP…, độ chặt yêu cầu K=0,95",
        "Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp trên hè), loại bể cáp 2 đan vuông",
        "Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp trên hè), loại bể cáp 1 đan dọc",
        "Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp dưới đường), loại bể cáp 2 đan vuông",
        "Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp dưới đường), loại bể cáp 1 đan dọc",
        "Gia công chân khung bể cáp cho loại bể cáp 2 đan vuông",
        "Gia công chân khung bể cáp cho loại bể cáp 1 đan dọc",
        "Xây bể cáp thông tin (bể 2 nắp đan vuông) bằng gạch chỉ trên hè 1 tầng ống",
        "Xây bể cáp thông tin (bể 1 nắp đan dọc) bằng gạch chỉ trên hè 1 tầng ống",
        "Xây bể cáp thông tin (bể 2 nắp đan vuông) bằng gạch chỉ dưới đường 1 tầng ống",
        "Xây bể cáp thông tin (bể 1 nắp đan dọc) bằng gạch chỉ dưới đường 1 tầng ống",
        "Sản xuất nắp đan bể xây gạch hoặc đá chẻ, trên hè 1200x500x70",
        "Sản xuất nắp đan bể xây gạch hoặc đá chẻ, dưới đường 1200x500x90",
        "Lắp đặt cấu kiện đối với bể 1 tầng cống. Loại nắp đan 1 đan dọc",
        "Lắp đặt cấu kiện đối với bể 1 tầng cống. Loại nắp đan 2 đan vuông",
        "Xây lắp Ganivo nắp bê tông 400x400 trên hè",
        "Xây lắp Ganivo nắp bê tông 400x400 dưới đường",

        # Nhóm 4: Hoàn trả / Công việc khác
        "Vận chuyển đất bằng ôtô tự đổ 5 tấn trong phạm vi <= 1000m, đất cấp II",
        "Vận chuyển đất bằng ôtô tự đổ 5 tấn trong phạm vi <= 1000m, đất cấp III",
        "Hoàn trả mặt hè gạch Terazzo",
        "Hoàn trả vỉa hè lát đá xanh",
        "Hoàn trả mặt hè gạch Nung",
        "Hoàn trả bê tông nền, đá 1x2, vữa BT M150 (hè lát gạch, đá, Bê tông bảo vệ ống đưới đường nhựa Asphan)",
        "Bê tông mặt đường, đá 1x2 - Chiều dày mặt đường ≤25cm, vữa BT M250",
        "Bê tông mặt đường, đá 1x2 - Chiều dày mặt đường ≤10cm, vữa BT M250",
        "Rải cấp phối đá dăm mặt đường đá nhựa cũ. Lớp dưới 25cm",
        "Rải cấp phối đá dăm mặt đường đá nhựa cũ. Lớp trên 18cm",
        "Tưới nhũ tương nhựa lót tiêu chuẩn 1,1kg/m2 thi công - nhũ tương nhựa - tưới thủ công",
        "Rải thảm bê tông asphan bảo vệ mặt đường. Hạt trung dày 7cm",
        "Tưới nhựa lót hoặc nhựa dính bám mặt đường, tiêu chuẩn 0,5kg/m2 - nhũ tương nhựa - tưới thủ công",
        "Rải thảm bê tông asphan bảo vệ mặt đường. Hạt mịn dày 5cm"
    ]
    grouped['Item_Sort'] = grouped['Hạng mục'].apply(lambda x: item_order.index(x) if x in item_order else 999)

    grouped = grouped.sort_values(['Nhóm', 'Item_Sort', 'Hạng mục']).drop(columns=['Item_Sort'])

    # Làm tròn để phục vụ cộng dồn chính xác
    grouped['Khối lượng'] = grouped['Khối lượng'].round(3)
    return grouped

# --- KHỞI TẠO DỮ LIỆU BẢNG MẶC ĐỊNH ---
if 'df' not in st.session_state:
    row = {
        "STT": 1, "Kết cấu rãnh": "AL", "Cấp đất": 3, "Bể đầu": "B1", "Bể cuối": "B3", "Dài tâm-tâm": 45.5, "Trùng rãnh": "Có",
        "Loại bể đầu": "1DD", "Chiều đặt": "Dọc", "Loại bể cuối": "2VDH", "Chiều đặt.1": "Ngang",
        "Số ống tầng 1": 2, "Loại ống tầng 1": "D110x6.8", "Độ sâu rãnh": 0.71, "Số tầng ống": 1, "Số ống tầng 2": 0, "Loại ống tầng 2": "Không ống",
        "Kiểu kết nối": "Bể - Bể"
    }
    row["Cảnh Báo Lỗi"] = validate_row(row, st.session_state.db_ket_cau)
    st.session_state.df = pd.DataFrame([row])

if 'df_be' not in st.session_state:
    row_be = {
        "STT": 1, "Kết cấu bể/ga": "AL", "Cấp đất": 3, "Vị trí bể": "GA1", "Loại bể": "1DD", "Sâu bể (Đo)": 1.2
    }
    st.session_state.df_be = pd.DataFrame([row_be])

# ==========================================
# GIAO DIỆN CHÍNH
# ==========================================

with st.sidebar:
    st.markdown("### 🛠️ Nhập liệu Thủ công")
    if st.button("➕ Thêm dòng mới (Tuyến)", use_container_width=True):
        new_item = {
            "STT": len(st.session_state.df) + 1, "Kết cấu rãnh": "AL", "Cấp đất": 3, "Bể đầu": "", "Bể cuối": "", "Dài tâm-tâm": 0.0, "Trùng rãnh": "Không",
            "Loại bể đầu": "Không có", "Chiều đặt": "Dọc", "Loại bể cuối": "Không có", "Chiều đặt.1": "Dọc",
            "Số ống tầng 1": 2, "Loại ống tầng 1": "D110x6.8", "Độ sâu rãnh": 0.6, "Số tầng ống": 1, "Số ống tầng 2": 0, "Loại ống tầng 2": "Không ống",
            "Kiểu kết nối": "Bể - Bể"
        }
        new_item["Cảnh Báo Lỗi"] = validate_row(new_item, st.session_state.db_ket_cau)
        new_row = pd.DataFrame([new_item])
        st.session_state.df = pd.concat([st.session_state.df, new_row], ignore_index=True)
        st.rerun()

    if st.button("➕ Thêm dòng mới (Bể Ga)", use_container_width=True):
        new_be = {
            "STT": len(st.session_state.df_be) + 1, "Kết cấu bể/ga": "AL", "Cấp đất": 3, "Vị trí bể": "", "Loại bể": "GH400", "Sâu bể (Đo)": 1.0
        }
        st.session_state.df_be = pd.concat([st.session_state.df_be, pd.DataFrame([new_be])], ignore_index=True)
        st.rerun()

    st.markdown("---")
    st.markdown("### 📥 Import / Export File")

    st.download_button(
        label="⬇️ Tải File Mẫu (Template) Excel",
        data=get_template_excel(),
        file_name="Template_NhapLieu_HaTangNgam.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

    uploaded_file = st.file_uploader("Kéo thả file Excel/CSV vào đây", type=["xlsx", "xls", "csv"])
    if uploaded_file is not None:
        try:
            # 1. Thuật toán chống lặp vô tận (Infinite Rerun Loop)
            import hashlib
            file_bytes = uploaded_file.getvalue()
            file_hash = hashlib.md5(file_bytes).hexdigest()

            if st.session_state.get("last_file_hash") != file_hash:
                has_error = False
                # Detect sheets flexibly
                if uploaded_file.name.endswith('.csv'):
                    df_import = pd.read_csv(uploaded_file)
                    df_be_import = pd.DataFrame()
                else:
                    excel_data = pd.read_excel(uploaded_file, sheet_name=None)
                    sheet_names = list(excel_data.keys())

                    df_import = excel_data.get('Data_Nhap_Lieu', pd.DataFrame())
                    if df_import.empty and len(sheet_names) > 0:
                        df_import = excel_data[sheet_names[0]]

                    df_be_import = excel_data.get('Data_Be_Ga', pd.DataFrame())
                    if df_be_import.empty and len(sheet_names) > 1:
                        df_be_import = excel_data[sheet_names[1]]

                # --- XỬ LÝ SHEET 1: TUYẾN ---
                if not df_import.empty:
                    df_import = normalize_cols(df_import, TEMPLATE_COLUMNS)

                    # Tự động điền STT nếu trống hoặc thiếu
                    if "STT" not in df_import.columns or df_import["STT"].isna().any():
                        df_import["STT"] = range(1, len(df_import) + 1)

                    # Normalize data (Only for existing data)
                    for char_col in ["Chiều đặt", "Chiều đặt.1"]:
                        if char_col in df_import.columns:
                            mask = df_import[char_col].notna() & (df_import[char_col].astype(str).str.strip() != "")
                            df_import.loc[mask, char_col] = df_import.loc[mask, char_col].astype(str).str.strip().str.upper().replace(
                                {"N": "Ngang", "NGANG": "Ngang", "D": "Dọc", "DỌC": "Dọc"}
                            )

                    if "Trùng rãnh" in df_import.columns:
                        df_import["Trùng rãnh"] = df_import["Trùng rãnh"].apply(map_trung_val)
                    if "Kết cấu rãnh" in df_import.columns:
                        df_import["Kết cấu rãnh"] = df_import["Kết cấu rãnh"].apply(map_kc_keyword)
                    if "Cấp đất" in df_import.columns:
                        df_import["Cấp đất"] = df_import["Cấp đất"].apply(map_cap_dat_val)

                    # Chuẩn hóa loại ống tầng 1 & 2
                    for pipe_col in ["Loại ống tầng 1", "Loại ống tầng 2"]:
                        if pipe_col in df_import.columns:
                            df_import[pipe_col] = df_import[pipe_col].apply(map_pipe_type)

                    for c in ["Dài tâm-tâm", "Độ sâu rãnh", "Số ống tầng 2", "Số tầng ống"]:
                        if c in df_import.columns:
                            df_import[c] = df_import[c].astype(str).str.replace(",", ".", regex=False)
                            df_import[c] = pd.to_numeric(df_import[c], errors="coerce")

                    # Tự động điền Số tầng ống theo Số ống tầng 2 nếu trống
                    if "Số tầng ống" in df_import.columns:
                        def default_floors(row):
                            val_floors = row.get("Số tầng ống")
                            val_pipe2 = row.get("Số ống tầng 2", 0)

                            p2 = float(val_pipe2) if not pd.isna(val_pipe2) else 0

                            if pd.isna(val_floors) or val_floors == 0:
                                if p2 > 0: return 2
                                else: return 1
                            return val_floors

                        df_import["Số tầng ống"] = df_import.apply(default_floors, axis=1)

                    if "Kiểu kết nối" in df_import.columns:
                        def clean_kieu_kn(v):
                            if pd.isna(v) or str(v).strip() == "": return None
                            s = str(v).strip().upper()
                            if "GANIVO" in s or "GA" in s: return "Ganivo - Ganivo, Bể"
                            if "BỂ" in s or "BE" in s: return "Bể - Bể"
                            return None
                        df_import["Kiểu kết nối"] = df_import["Kiểu kết nối"].apply(clean_kieu_kn)

                    errors = []
                    for _, row in df_import.iterrows():
                        try:
                            err = validate_row(row, st.session_state.db_ket_cau)
                            if err: has_error = True
                            errors.append(err)
                        except: errors.append("Lỗi hệ thống")

                    df_import["Cảnh Báo Lỗi"] = errors
                    st.session_state.df = df_import

                # --- XỬ LÝ SHEET 2: BỂ GA ---
                if not df_be_import.empty:
                    df_be_import = normalize_cols(df_be_import, WELL_IMPORT_COLUMNS)

                    # Tự động điền STT nếu trống hoặc thiếu
                    if "STT" not in df_be_import.columns or df_be_import["STT"].isna().any():
                        df_be_import["STT"] = range(1, len(df_be_import) + 1)

                    if "Kết cấu bể/ga" in df_be_import.columns:
                        df_be_import["Kết cấu bể/ga"] = df_be_import["Kết cấu bể/ga"].apply(map_kc_keyword)
                    if "Cấp đất" in df_be_import.columns:
                        df_be_import["Cấp đất"] = df_be_import["Cấp đất"].apply(map_cap_dat_val)
                    if "Sâu bể (Đo)" in df_be_import.columns:
                        df_be_import["Sâu bể (Đo)"] = df_be_import["Sâu bể (Đo)"].astype(str).str.replace(",", ".", regex=False)
                        df_be_import["Sâu bể (Đo)"] = pd.to_numeric(df_be_import["Sâu bể (Đo)"], errors="coerce")

                    # Validate
                    be_errors = []
                    for _, row in df_be_import.iterrows():
                        be_err = validate_be_row(row)
                        if be_err: has_error = True
                        be_errors.append(be_err)
                    df_be_import["Cảnh Báo Lỗi"] = be_errors
                    st.session_state.df_be = df_be_import

                st.session_state.last_file_hash = file_hash
                st.session_state.import_count = st.session_state.get("import_count", 0) + 1

                if has_error:
                    st.session_state.import_status = ("warning", "⚠️ Đã nạp dữ liệu nhưng phát hiện một số dòng chưa hợp lệ. Vui lòng kiểm tra cột 'Cảnh Báo Lỗi'!")
                else:
                    st.session_state.import_status = ("success", "✅ Import dữ liệu thành công!")
                    st.session_state.auto_calc = True
                st.rerun()

            # Hiển thị thông báo trạng thái sau khi rerun
            if "import_status" in st.session_state:
                status_type, status_msg = st.session_state.import_status
                if status_type == "success": st.success(status_msg)
                else: st.warning(status_msg)

        except Exception as e:
            st.error(f"❌ Lỗi xử lý file: {str(e)}")
            st.code(f"Traceback: {e}")

st.title("🏗️ Công cụ Bóc tách Khối lượng Hạ tầng Ngầm")

tab1, tab2, tab3 = st.tabs(["🚀 Tính Toán & Báo Cáo", "🔍 Tra Cứu Thông Số", "📑 Các hạng mục tính toán"])

with tab1:
    column_config = {
        "STT": st.column_config.NumberColumn("STT", disabled=True, width="small"),
        "Kết cấu rãnh": st.column_config.SelectboxColumn("Kết cấu rãnh", options=RAW_KET_CAU, required=True),
        "Cấp đất": st.column_config.SelectboxColumn("Cấp đất", options=DATA_CAP_DAT, required=True),
        "Trùng rãnh": st.column_config.SelectboxColumn("Trùng rãnh", options=["Có", "Không"], required=True),
        "Loại bể đầu": st.column_config.SelectboxColumn("Loại bể đầu", options=WELL_NAMES, required=True),
        "Chiều đặt": st.column_config.SelectboxColumn("Chiều đặt", options=["Dọc", "Ngang"], required=True),
        "Loại bể cuối": st.column_config.SelectboxColumn("Loại bể cuối", options=WELL_NAMES_END, required=True),
        "Chiều đặt.1": st.column_config.SelectboxColumn("Chiều đặt.1 (Cuối)", options=["Dọc", "Ngang"], required=True),
        "Số ống tầng 1": st.column_config.SelectboxColumn("Số ống tầng 1", options=[1, 2], required=True),
        "Loại ống tầng 1": st.column_config.SelectboxColumn("Loại ống tầng 1", options=DATA_LOAI_ONG, required=True),
        "Độ sâu rãnh": st.column_config.NumberColumn("Độ sâu rãnh", format="%.3f", required=True),
        "Số tầng ống": st.column_config.SelectboxColumn("Số tầng ống", options=[1, 2], required=True),
        "Số ống tầng 2": st.column_config.SelectboxColumn("Số ống tầng 2", options=[0, 1, 2], required=True),
        "Loại ống tầng 2": st.column_config.SelectboxColumn("Loại ống tầng 2", options=DATA_LOAI_ONG, required=True),
        "Dài tâm-tâm": st.column_config.NumberColumn("Dài tâm-tâm", format="%.3f", required=True),
        "Kiểu kết nối": st.column_config.SelectboxColumn("Kiểu kết nối (*)", options=["Bể - Bể", "Ganivo - Ganivo, Bể"], required=True),
        "Cảnh Báo Lỗi": st.column_config.TextColumn("⚠️ Cảnh Báo Lỗi", disabled=True, width="large")
    }

    # --- CẬP NHẬT CẢNH BÁO LIVE ---
    if not st.session_state.df.empty:
        st.session_state.df["Cảnh Báo Lỗi"] = st.session_state.df.apply(lambda r: validate_row(r, st.session_state.db_ket_cau), axis=1)

    # Dùng key động để force refresh khi import
    editor_key = f"editor_tuyen_{st.session_state.get('import_count', 0)}"
    be_key = f"editor_be_{st.session_state.get('import_count', 0)}"

    with st.expander("📝 1. Bảng Nhập Liệu Tuyến (Rãnh Cáp)", expanded=st.session_state.tables_expanded):
        edited_df = st.data_editor(
            st.session_state.df,
            column_config=column_config,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            key=editor_key
        )

    if not edited_df.equals(st.session_state.df):
        st.session_state.df = edited_df.copy()
        st.rerun()

    if not st.session_state.df_be.empty:
        st.session_state.df_be["Cảnh Báo Lỗi"] = st.session_state.df_be.apply(validate_be_row, axis=1)

    with st.expander("🕳️ 2. Bảng Nhập Liệu Bể Ga", expanded=st.session_state.tables_expanded):
        column_config_be = {
            "STT": st.column_config.NumberColumn("STT", disabled=True, width="small"),
            "Kết cấu bể/ga": st.column_config.SelectboxColumn("Kết cấu bể/ga", options=RAW_KET_CAU, required=True),
            "Cấp đất": st.column_config.SelectboxColumn("Cấp đất", options=DATA_CAP_DAT, required=True),
            "Vị trí bể": st.column_config.TextColumn("Vị trí bể", required=True),
            "Loại bể": st.column_config.SelectboxColumn("Loại bể", options=WELL_NAMES, required=True),
            "Sâu bể (Đo)": st.column_config.NumberColumn("Sâu bể (Đo)", min_value=0.0, step=0.001, format="%.3f m"),
            "Cảnh Báo Lỗi": st.column_config.TextColumn("⚠️ Cảnh Báo Lỗi", disabled=True, width="large")
        }

        edited_df_be = st.data_editor(
            st.session_state.df_be,
            column_config=column_config_be,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            key=be_key
        )

    if not edited_df_be.equals(st.session_state.df_be):
        st.session_state.df_be = edited_df_be.copy()
        st.rerun()

    col_btn1, col_btn2 = st.columns([1, 1])
    with col_btn1:
        calc_clicked = st.button("🚀 TÍNH TOÁN & XUẤT BÁO CÁO", type="primary", use_container_width=True)

    # Tự động kích hoạt tính toán nếu có cờ auto_calc
    should_calculate = calc_clicked
    if st.session_state.get("auto_calc", False):
        should_calculate = True
        st.session_state.auto_calc = False # Reset cờ ngay sau khi nhận

    if should_calculate:
        st.session_state.tables_expanded = False # Tự động co bảng nhập liệu khi tính toán
        with st.spinner("Đang chạy thuật toán QS..."):
            all_results = []
            tuyen_warnings = {}

            for index, row in edited_df.iterrows():
                try:
                    L_tong = float(row["Dài tâm-tâm"])
                    if pd.isna(L_tong) or L_tong == 0: continue
                except:
                    continue

                tuyen = f"Đoạn {clean_excel_value(row['Bể đầu'])} - {clean_excel_value(row['Bể cuối'])}"

                loai_be_dau = clean_excel_value(row.get("Loại bể đầu", ""))
                cd_dau = clean_excel_value(row.get("Chiều đặt", "")) or "Dọc"
                loai_be_cuoi = clean_excel_value(row.get("Loại bể cuối", ""))
                cd_cuoi = clean_excel_value(row.get("Chiều đặt.1", "")) or "Dọc"
                kieu_ket_noi = row.get("Kiểu kết nối")

                if pd.isna(kieu_ket_noi) or not kieu_ket_noi:
                    st.error(f"Dòng {index+1}: Thiếu 'Kiểu kết nối'. Vui lòng chọn Bể-Bể hoặc Ganivo - Ganivo, Bể.")
                    continue

                # --- XỬ LÝ SỐ ỐNG VÀ KẾT CẤU ---
                so_tang = int(row.get("Số tầng ống", 1)) if not pd.isna(row.get("Số tầng ống")) else 1
                # 1 tầng tối đa 2 ống
                so_ong_t1 = min(int(row.get("Số ống tầng 1", 0)), 2) if not pd.isna(row.get("Số ống tầng 1")) else 0
                so_ong_t2 = min(int(row.get("Số ống tầng 2", 0)), 2) if not pd.isna(row.get("Số ống tầng 2")) else 0
                if so_tang == 1:
                    so_ong_t2 = 0

                # Tổng số ống để xác định mẫu kết cấu và độ sâu thiết kế
                tong_so_ong = so_ong_t1 + so_ong_t2
                if tong_so_ong == 0: tong_so_ong = 1

                ket_cau_raw = clean_excel_value(row["Kết cấu rãnh"])
                H_temp = float(row["Độ sâu rãnh"]) if not pd.isna(row["Độ sâu rãnh"]) else 0.6
                ket_cau = map_ket_cau(ket_cau_raw, tong_so_ong, kieu_ket_noi)

                if ket_cau not in st.session_state.db_ket_cau:
                    st.warning(f"Bỏ qua tuyến {tuyen} do không map được kết cấu ({ket_cau}).")
                    continue

                H_thuc = float(row["Độ sâu rãnh"]) if not pd.isna(row["Độ sâu rãnh"]) else 0.6
                H_def = st.session_state.db_ket_cau[ket_cau]["H_def"]

                W_top = st.session_state.db_ket_cau[ket_cau]["W_top"]
                W_bot = st.session_state.db_ket_cau[ket_cau]["W_bot"]

                key_dau = f"{loai_be_dau} ({cd_dau})" if loai_be_dau else "Không có"
                key_cuoi = f"{loai_be_cuoi} ({cd_cuoi})" if loai_be_cuoi else "Không có"

                # Khấu trừ bể = (Nửa bể đầu) + (Nửa bể cuối) - Dùng BÌ cho đào đất/phá dỡ
                L_tru_dau = DB_BE.get(key_dau, {}).get("bi", 0.0) / 2
                L_tru_cuoi = DB_BE.get(key_cuoi, {}).get("bi", 0.0) / 2
                L_actual = L_tong - (L_tru_dau + L_tru_cuoi)
                if L_actual < 0: L_actual = 0

                # Chiều dài ống thực tế - Dùng LÒNG theo yêu cầu
                L_long_dau = DB_BE.get(key_dau, {}).get("long", 0.0) / 2
                L_long_cuoi = DB_BE.get(key_cuoi, {}).get("long", 0.0) / 2
                L_pipe_actual = L_tong - (L_long_dau + L_long_cuoi)
                if L_pipe_actual < 0: L_pipe_actual = 0

                # --- TÍNH ĐÀO ĐẤT ---
                H = H_temp

                # Xác định cao độ phá dỡ (phá dỡ mặt đường)
                h_pha_do = 0.0
                raw_upper = ket_cau_raw.upper()
                if "AL" in raw_upper: h_pha_do = 0.12
                elif "ĐBT" in raw_upper: h_pha_do = 0.20
                elif "HBT" in raw_upper: h_pha_do = 0.10
                elif any(x in raw_upper for x in ["TE", "ĐX", "GN"]): h_pha_do = 0.05
                elif "BLOCK" in raw_upper: h_pha_do = 0.06

                H_dao = max(0, H - h_pha_do)
                S_dao_full = ((W_top + W_bot) / 2) * H
                S_dao_thuc = ((W_top + W_bot) / 2) * H_dao

                # Kiểm tra trùng rãnh
                trung_ranh = clean_excel_value(row["Trùng rãnh"]).lower()
                is_trung = "có" in trung_ranh

                V_dao_full = S_dao_full * L_actual if not is_trung else 0.0
                V_dao_report = S_dao_thuc * L_actual if not is_trung else 0.0

                # Biến lưu trữ khối lượng của dòng này để tính Vận chuyển
                row_v_pha_do = 0
                row_v_dao = V_dao_report
                row_v_backfill = 0

                # 1. Thêm Phá dỡ (nếu có)
                if h_pha_do > 0 and not is_trung:
                    row_v_pha_do = W_top * h_pha_do * L_actual

                    if "AL" in raw_upper:
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": tuyen, "Hạng mục": "Phá dỡ kết cấu mặt đường bê tông Asphalt",
                            "ĐVT": "m3", "Diễn giải": f"{f3(L_actual)} * {f3(W_top)} * {f3(h_pha_do)}",
                            "Khối lượng": round(row_v_pha_do, 3)
                        })
                    elif "ĐBT" in raw_upper or "HBT" in raw_upper:
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": tuyen, "Hạng mục": "Phá dỡ kết cấu bê tông không cốt thép bằng búa căn",
                            "ĐVT": "m3", "Diễn giải": f"{f3(L_actual)} * {f3(W_top)} * {f3(h_pha_do)}",
                            "Khối lượng": round(row_v_pha_do, 3)
                        })
                    elif any(x in raw_upper for x in ["TE", "ĐX", "GN"]):
                        sv_bt = W_top * 0.08 * L_actual
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": tuyen, "Hạng mục": "Phá dỡ kết cấu bê tông không cốt thép bằng búa căn",
                            "ĐVT": "m3", "Diễn giải": f"{f3(L_actual)} * {f3(W_top)} * 0.08",
                            "Khối lượng": round(sv_bt, 3)
                        })

                    # Bổ sung phá dỡ nền hè các loại cho kết cấu Terrazo và Block
                    if any(x in raw_upper for x in ["TE", "ĐX", "GN"]) or "BLOCK" in raw_upper:
                        ten_pha_he = "Phá dỡ nền hè gạch Block bằng thủ công" if "BLOCK" in raw_upper else "Phá dỡ nền hè các loại (Gạch giả đá,Terazzo, đá xanh, hạ long, Ceramic)"
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": tuyen,
                            "Hạng mục": ten_pha_he,
                            "ĐVT": "m2", "Diễn giải": f"{f3(L_actual)} * {f3(W_top)}",
                            "Khối lượng": round(L_actual * W_top, 3)
                        })

                    # Thêm Cắt mặt đường/hè
                    if any(x in raw_upper for x in ["TE", "ĐX", "GN"]) or "HBT" in raw_upper:
                        ten_cat = "Cắt mặt hè các loại"
                    elif "AL" in raw_upper or "ĐBT" in raw_upper:
                        ten_cat = "Cắt mặt đường (BTXM 20cm, Asphalt)"
                    else:
                        ten_cat = ""

                    if ten_cat:
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": tuyen, "Hạng mục": ten_cat,
                            "ĐVT": "100m", "Diễn giải": f"({f3(L_actual)} * 2) / 100",
                            "Khối lượng": round((L_actual * 2) / 100, 3)
                        })

                # 2. Thêm Đào đất
                if not is_trung:
                    cap_dat = row.get("Cấp đất", 3)
                    if str(cap_dat) == "2" or cap_dat == 2:
                        ten_dao = "Đào đất rãnh cáp đặt ống, bệ POP, Giá đỡ hộp. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp II"
                    elif str(cap_dat) == "3" or cap_dat == 3:
                        if H_dao <= 1.0:
                            ten_dao = "Đào đất rãnh cáp đặt ống. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp III"
                        else:
                            ten_dao = "Đào đất rãnh cáp, hố ga, hố trồng cột. Chiều rộng rãnh đào <=3m, sâu <=2m. Đất cấp III"
                    else:
                        ten_dao = f"Đào đất cấp {cap_dat}"
                    ghi_chu_dao = f"(( {f3(W_top)} + {f3(W_bot)} ) / 2) * {f3(H_dao)} * {f3(L_actual)}"
                    all_results.append({
                        "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": tuyen, "Hạng mục": ten_dao,
                        "ĐVT": "m3", "Diễn giải": ghi_chu_dao, "Khối lượng": round(V_dao_report, 3)
                    })

                # --- TÍNH ỐNG NHỰA TRỪ HAO ---
                loai_ong_t1 = clean_excel_value(row.get("Loại ống tầng 1", "D110x5.5"))
                loai_ong_t2 = clean_excel_value(row.get("Loại ống tầng 2", "Không ống"))

                def extract_ong(loai_chuoi, so_ong_tang):
                    res = []
                    if "Không ống" in loai_chuoi or so_ong_tang == 0:
                        return res

                    parts = [p.strip() for p in loai_chuoi.split('+')]
                    if len(parts) == 1:
                        res.append((parts[0], so_ong_tang))
                    elif len(parts) == 2 and so_ong_tang == 2:
                        res.append((parts[0], 1))
                        res.append((parts[1], 1))
                    else:
                        res.append((loai_chuoi, so_ong_tang))
                    return res

                danh_sach_ong = extract_ong(loai_ong_t1, so_ong_t1)
                if so_tang == 2:
                    danh_sach_ong.extend(extract_ong(loai_ong_t2, so_ong_t2))

                tong_d110 = 0
                tong_d61 = 0
                for loai_o, count_o in danh_sach_ong:
                    if "D110" in loai_o: tong_d110 += count_o
                    if "D61" in loai_o: tong_d61 += count_o

                    all_results.append({
                        "Nhóm": "0. Vật tư", "Tuyến/Đoạn": tuyen, "Hạng mục": f"Ống nhựa {loai_o}",
                        "ĐVT": "m", "Diễn giải": f"{count_o} * {f3(L_pipe_actual)} * 1.02",
                        "Khối lượng": round(L_pipe_actual * count_o * 1.02, 3)
                    })

                # NHÓM 2: LẮP ĐẶT (Bắt buộc nhân số ống theo yêu cầu)
                if tong_d110 > 0:
                    all_results.append({
                        "Nhóm": "2. Thi công nền tuyến", "Tuyến/Đoạn": tuyen,
                        "Hạng mục": "Lắp ống dẫn cáp, loại ống PVC F <= 114 mm, nong một đầu . Số ống tổ hợp <= 3",
                        "ĐVT": "100m", "Diễn giải": f"({tong_d110} * {f3(L_pipe_actual)} * 1.02) / 100",
                        "Khối lượng": round((L_pipe_actual * tong_d110 * 1.02) / 100, 3)
                    })

                if tong_d61 > 0:
                    all_results.append({
                        "Nhóm": "2. Thi công nền tuyến", "Tuyến/Đoạn": tuyen,
                        "Hạng mục": "Lắp ống dẫn cáp, loại ống PVC F <= 60 mm, nong một đầu . Số ống tổ hợp <= 3",
                        "ĐVT": "100m", "Diễn giải": f"({tong_d61} * {f3(L_pipe_actual)} * 1.02) / 100",
                        "Khối lượng": round((L_pipe_actual * tong_d61 * 1.02) / 100, 3)
                    })

                # --- VẬT TƯ HOÀN TRẢ & ĐẤT LẤP ---
                V_cung_m3 = 0

                # B1: Tính tổng chiều cao cố định
                H_cung = sum([float(l["h"]) for l in st.session_state.db_ket_cau[ket_cau]["layers"] if str(l["h"]).lower() != "auto"])

                def get_max_d_of_layer(loai_chuoi, so_ong_tang):
                    if "Không ống" in loai_chuoi or so_ong_tang == 0:
                        return 0.0
                    d_max = 0.0
                    if "D110" in loai_chuoi: d_max = max(d_max, 0.11)
                    if "D61" in loai_chuoi: d_max = max(d_max, 0.061)
                    if "D32" in loai_chuoi: d_max = max(d_max, 0.032)
                    return d_max

                h_cat_min = get_max_d_of_layer(loai_ong_t1, so_ong_t1)
                if so_tang == 2:
                    h_cat_min += get_max_d_of_layer(loai_ong_t2, so_ong_t2)
                
                # Bổ sung lớp đệm cát bảo vệ ống tối thiểu: 0.05m dưới + 0.05m trên = 0.1m
                h_cat_min += 0.1

                H_min = H_cung + h_cat_min
                adjusted_layers = []

                if H >= H_min:
                    for layer in st.session_state.db_ket_cau[ket_cau]["layers"]:
                        if str(layer["h"]).lower() == "auto":
                            h_layer = H - H_cung
                            adjusted_layers.append({"name": layer["name"], "h": h_layer, "type": layer["type"]})
                        else:
                            adjusted_layers.append({"name": layer["name"], "h": float(layer["h"]), "type": layer["type"]})
                else:
                    if not is_trung:
                        tuyen_warnings[tuyen] = f"Sâu rãnh đào ({f3(H)}m) < Độ sâu tối thiểu ({f3(H_min)}m). Các lớp nền bề mặt sẽ bị co giảm!"
                    h_cat_actual = h_cat_min if H >= h_cat_min else H # Ưu tiên cát trước, nếu k đủ đào thì cát cũng k đủ
                    remaining_H = max(0.0, H - h_cat_actual)

                    fixed_layers = [l for l in st.session_state.db_ket_cau[ket_cau]["layers"] if str(l["h"]).lower() != "auto"]
                    auto_layer = next((l for l in st.session_state.db_ket_cau[ket_cau]["layers"] if str(l["h"]).lower() == "auto"), None)

                    for layer in fixed_layers:
                        h_req = float(layer["h"])
                        h_alloc = min(h_req, remaining_H)
                        remaining_H -= h_alloc
                        adjusted_layers.append({"name": layer["name"], "h": h_alloc, "type": layer["type"]})

                    if auto_layer:
                        adjusted_layers.append({"name": auto_layer["name"], "h": h_cat_actual, "type": auto_layer["type"]})

                # B2: Lặp từng layer tính khối lượng
                if not is_trung:
                    current_depth = 0.0
                    for layer in adjusted_layers:
                        h_l = layer["h"]
                        if h_l <= 0: continue
                        name_l = layer["name"]

                        # Bổ sung tính toán hạng mục Rải thảm bê tông asphan Hạt trung quy đổi 100m2
                        if name_l == "BT nhựa hạt trung":
                            all_results.append({
                                "Nhóm": "4. Công việc khác", "Tuyến/Đoạn": tuyen,
                                "Hạng mục": "Tưới nhựa lót hoặc nhựa dính bám mặt đường, tiêu chuẩn 0,5kg/m2 - nhũ tương nhựa - tưới thủ công",
                                "ĐVT": "10m2", "Diễn giải": f"({f3(L_actual)} * {f3(W_top)}) / 10",
                                "Khối lượng": round((L_actual * W_top) / 10, 3)
                            })
                            all_results.append({
                                "Nhóm": "4. Công việc khác", "Tuyến/Đoạn": tuyen,
                                "Hạng mục": "Rải thảm bê tông asphan bảo vệ mặt đường. Hạt trung dày 7cm",
                                "ĐVT": "100m2", "Diễn giải": f"({f3(L_actual)} * {f3(W_top)}) / 100",
                                "Khối lượng": round((L_actual * W_top) / 100, 3)
                            })
                            current_depth += h_l
                            continue

                        type_l = layer["type"]

                        if type_l == "m2":
                            w1 = W_top - (W_top - W_bot) * (current_depth / H) if H > 0 else W_top
                            kl = w1 * L_actual
                            dien_giai_str = f"{f3(L_actual)} * {f3(w1)}"

                            if name_l == "BT nhựa hạt mịn":
                                all_results.append({
                                    "Nhóm": "4. Công việc khác", "Tuyến/Đoạn": tuyen,
                                    "Hạng mục": "Tưới nhũ tương nhựa lót tiêu chuẩn 1,1kg/m2 thi công - nhũ tương nhựa - tưới thủ công",
                                    "ĐVT": "10m2", "Diễn giải": f"({f3(L_actual)} * {f3(W_top)}) / 10",
                                    "Khối lượng": round((L_actual * W_top) / 10, 3)
                                })
                                type_l = "100m2"
                                kl = (L_actual * W_top) / 100
                                dien_giai_str = f"({f3(L_actual)} * {f3(W_top)}) / 100"
                        else:
                            w1 = W_top - (W_top - W_bot) * (current_depth / H) if H > 0 else W_top
                            w2 = W_top - (W_top - W_bot) * ((current_depth + h_l) / H) if H > 0 else W_top

                            w_avg_layer = (w1 + w2) / 2
                            kl = w_avg_layer * h_l * L_actual
                            dien_giai_str = f"(({f3(w1)} + {f3(w2)}) / 2) * {f3(h_l)} * {f3(L_actual)}"

                            if "phân rải và đầm nén cát" in name_l.lower() or "cát đen đầm chặt" in name_l.lower():
                                def get_r_squared_part(loai_chuoi, count):
                                    r = 0.0
                                    if "D110" in loai_chuoi: r = 0.055
                                    elif "D61" in loai_chuoi: r = 0.0305
                                    elif "D32" in loai_chuoi: r = 0.016
                                    if r == 0: return 0.0, ""
                                    area = 3.14 * (r**2) * count
                                    prefix = f"{count} * " if count > 1 else ""
                                    return area, f"{prefix}{r} * {r}"

                                v_total_deduct_area = 0.0
                                r_parts = []
                                for o_name, o_count in danh_sach_ong:
                                    a_o, d_o = get_r_squared_part(o_name, o_count)
                                    if a_o > 0:
                                        v_total_deduct_area += a_o
                                        r_parts.append(d_o)

                                # Net Volume for the layer
                                kl_net = (w_avg_layer * h_l - v_total_deduct_area) * L_actual
                                if kl_net < 0: kl_net = 0
                                kl = kl_net # For row_v_backfill calculation

                                mapped_name = DISPLAY_NAME_MAP.get(name_l, name_l)
                                nhom_layer = "2. Thi công nền tuyến"
                                
                                # -- GỘP CHUNG 1 DÒNG TÍNH TOÁN (Dương và Âm) --
                                kl_bulk = w_avg_layer * h_l * L_actual
                                desc_bulk = f"(({f3(w1)} + {f3(w2)}) / 2 * {f3(h_l)}) * {f3(L_actual)}"
                                
                                if r_parts:
                                    inner_sum = " + ".join(r_parts)
                                    if len(r_parts) > 1: inner_sum = f"({inner_sum})"
                                    area_desc_pipe = f"3.14 * {inner_sum}"
                                    
                                    kl_deduct = v_total_deduct_area * L_actual
                                    desc_deduct = f"({area_desc_pipe}) * {f3(L_actual)}"
                                    
                                    desc_combined = f"{desc_bulk} - {desc_deduct}"
                                    kl_combined = max(0, kl_bulk - kl_deduct)
                                else:
                                    desc_combined = desc_bulk
                                    kl_combined = kl_bulk

                                all_results.append({
                                    "Nhóm": nhom_layer, "Tuyến/Đoạn": tuyen, "Hạng mục": mapped_name,
                                    "ĐVT": type_l, "Diễn giải": desc_combined, "Khối lượng": round(kl_combined, 4)
                                })
                                
                                # Skip the default append below
                                current_depth += h_l
                                continue

                        if type_l == "m3" and "đất đầm chặt" in name_l.lower():
                            row_v_backfill += kl

                        nhom_layer = "2. Thi công nền tuyến"
                        mapped_name = DISPLAY_NAME_MAP.get(name_l, name_l)

                        # Bổ sung: Nếu kết cấu là ĐX hoặc GN thì đổi tên hạng mục hoàn trả
                        if name_l == "Lát gạch terazo,BT,đá xanh + vữa":
                            if raw_upper == "ĐX":
                                mapped_name = "Hoàn trả vỉa hè lát đá xanh"
                            elif raw_upper == "GN":
                                mapped_name = "Hoàn trả mặt hè gạch Nung"

                        # Các hạng mục hoàn trả bề mặt hoặc móng đường sẽ đưa vào Nhóm 4
                        cong_viec_khac = ["Đá dăm", "Bê tông", "BT nhựa", "Hoàn trả"]
                        if any(cv in mapped_name or cv in name_l for cv in cong_viec_khac):
                            nhom_layer = "4. Công việc khác"

                        all_results.append({
                            "Nhóm": nhom_layer, "Tuyến/Đoạn": tuyen, "Hạng mục": mapped_name,
                            "ĐVT": type_l, "Diễn giải": dien_giai_str, "Khối lượng": round(kl, 3)
                        })
                        current_depth += h_l

                if not is_trung:
                    if "AL" in raw_upper or "ASPHALT" in raw_upper:
                        row_v_vc = row_v_pha_do + row_v_dao
                        dien_giai_vc = f"({f3(row_v_dao)} + {f3(row_v_pha_do)}) / 100"
                    elif "BLOCK" in raw_upper:
                        row_v_vc = row_v_dao - row_v_backfill
                        dien_giai_vc = f"({f3(row_v_dao)} - {f3(row_v_backfill)}) / 100"
                    elif any(x in raw_upper for x in ["TE", "ĐX", "GN", "GBT_DA"]):
                        row_v_vc = row_v_dao + row_v_pha_do - row_v_backfill
                        dien_giai_vc = f"({f3(row_v_dao)} + {f3(row_v_pha_do)} - {f3(row_v_backfill)}) / 100"
                    else:
                        row_v_vc = row_v_pha_do + row_v_dao - row_v_backfill
                        dien_giai_vc = f"({f3(row_v_dao)} + {f3(row_v_pha_do)} - {f3(row_v_backfill)}) / 100"

                    if row_v_vc > 0:
                        cap_dat = row.get("Cấp đất", 3)
                        ten_vc = "Vận chuyển đất bằng ôtô tự đổ 5 tấn trong phạm vi <= 1000m, đất cấp II" if str(cap_dat) == "2" or cap_dat == 2 else "Vận chuyển đất bằng ôtô tự đổ 5 tấn trong phạm vi <= 1000m, đất cấp III"
                        all_results.append({
                            "Nhóm": "4. Công việc khác", "Tuyến/Đoạn": tuyen,
                            "Hạng mục": ten_vc,
                            "ĐVT": "100m3", "Diễn giải": dien_giai_vc,
                            "Khối lượng": round(row_v_vc / 100, 4)
                        })

            # --- DỮ LIỆU PHƯƠNG PHÁP TÍNH (DÙNG CHO EXPORT) ---
            methodology_data = [
                ["Nhóm 0. Vật tư", "Ống nhựa D110, D61, D32 (Theo thực tế chủng loại)", "Cung cấp ống nhựa. Tính theo chiều dài rãnh thực tế sau khi đã trừ đi phần chiếm chỗ của ga/bể cáp, nhân hệ số hao hụt 1.02.", "L_ống × Số_lượng_ống × 1.02"],
                ["Quy tắc chung", "Thông số Chiều rộng (Width)", "R_miệng; R_đáy: Chiều rộng tại miệng và đáy rãnh đào (toàn rãnh).\nR_miệng_lớp; R_đáy_lớp: Chiều rộng tại đỉnh và đáy của riêng lớp vật liệu đó.\n((R_miệng_lớp + R_đáy_lớp)/2): Chiều rộng trung bình của lớp vật liệu.", "Tra cứu tại Tab 2 cho từng loại kết cấu"],
                ["Nhóm 0. Vật tư", "Quy tắc tính chiều dài (Internal)", "Phần mềm tự động trừ kích thước ga/bể ở 2 đầu tuyến dựa trên loại bể và chiều đặt (Dọc/Ngang) được chọn.", "Lrãnh = Ltâm-tâm - (Bì_bể_1/2) - (Bì_bể_2/2)\nLống = Ltâm-tâm - (Lòng_bể_1/2) - (Lòng_bể_2/2)"],
                ["Nhóm 1. Phá dỡ nền tuyến", "Cắt mặt hè các loại", "Cắt mép hè dọc theo Tuyến hoặc chu vi Bể ga", "Tuyến: L_rãnh × 2 | Bể ga: 2 × (D_bì + R_bì)"],
                ["Nhóm 1. Phá dỡ nền tuyến", "Cắt mặt đường (BTXM 20cm, Asphalt)", "Cắt mép đường dọc theo Tuyến hoặc chu vi Bể ga", "Tuyến: L_rãnh × 2 | Bể ga: 2 × (D_bì + R_bì)"],
                ["Nhóm 1. Phá dỡ nền tuyến", "Phá dỡ nền hè các loại (Gạch giả đá,Terazzo, đá xanh, hạ long, Ceramic)", "Phá lớp trang trí bề mặt vỉa hè", "Tuyến: R_miệng × L_rãnh | Bể ga: D_bì × R_bì"],
                ["Nhóm 1. Phá dỡ nền tuyến", "Phá dỡ kết cấu bê tông không cốt thép bằng búa căn", "Phá các lớp móng bê tông M150, M250", "Tuyến: ((R_miệng + R_đáy) / 2) × Dày_BT × L_rãnh | Bể ga: D_bì × R_bì × Dày_BT"],
                ["Nhóm 1. Phá dỡ nền tuyến", "Phá dỡ kết cấu mặt đường bê tông Asphalt", "Phá dỡ lớp bê tông nhựa hiện trạng", "Tuyến: R_miệng × 0.12 × L_rãnh | Bể ga: D_bì × R_bì × 0.12"],
                ["Nhóm 1. Phá dỡ nền tuyến", "Đào đất rãnh cáp đặt ống, bệ POP, Giá đỡ hộp. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp II", "Đào đất cấp 2 cho rãnh hoặc bể ga sâu <= 1m", "Tuyến: ((R_miệng + R_đáy) / 2) × H_đào × L_rãnh | Bể ga: D_bì × R_bì × (S_đo + C_đáy)"],
                ["Nhóm 1. Phá dỡ nền tuyến", "Đào đất rãnh cáp đặt ống. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp III", "Đào đất cấp 3 cho rãnh hoặc bể ga sâu <= 1m", "Tuyến: ((R_miệng + R_đáy) / 2) × H_đào × L_rãnh | Bể ga: D_bì × R_bì × (S_đo + C_đáy)"],
                ["Nhóm 1. Phá dỡ nền tuyến", "Đào đất rãnh cáp, hố ga, hố trồng cột. Chiều rộng rãnh đào <=3m, sâu <=2m. Đất cấp III", "Đào đất cấp 3 cho rãnh hoặc bể ga sâu > 1m", "Tuyến: ((R_miệng + R_đáy) / 2) × H_đào × L_rãnh | Bể ga: D_bì × R_bì × (S_đo + C_đáy)"],
                ["Nhóm 2. Thi công nền tuyến", "Lắp ống dẫn cáp, loại ống PVC F <= 114 mm, nong một đầu . Số ống tổ hợp <= 3", "Nhân công lắp đặt tổ hợp ống D110 (Bao gồm hao hụt 1.02)", "(L_ống × Số_lượng_ống × 1.02) / 100"],
                ["Nhóm 2. Thi công nền tuyến", "Lắp ống dẫn cáp, loại ống PVC F <= 60 mm, nong một đầu . Số ống tổ hợp <= 3", "Nhân công lắp đặt tổ hợp ống D61 (Bao gồm hao hụt 1.02)", "(L_ống × Số_lượng_ống × 1.02) / 100"],
                ["Nhóm 2. Thi công nền tuyến", "Phân rải và đầm nén cát tuyến ống dẫn cáp thông tin. Đầm bằng thủ công", "Lớp lót bảo vệ ống rãnh cáp", "(V_lấp_đầy - V_ống)"],
                ["Nhóm 2. Thi công nền tuyến", "Đắp đất nền móng công trình , độ chặt yêu cầu K=0,95", "Đất đắp hoàn trả rãnh cáp", "((R_miệng_lớp + R_đáy_lớp) / 2) × H_đất × L_rãnh"],
                ["Nhóm 3. Thi công bể ga", "Đắp đất xung quanh thành bể, xung quanh tủ POP…, độ chặt yêu cầu K=0,95", "Đắp đất khe hở thành bể ga", "(S_bì - S_thân) × H_đắp"],
                ["Nhóm 3. Thi công bể ga", "Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp trên hè), loại bể cáp 2 đan vuông / 1 đan dọc", "Khung sắt cho bể xây gạch", "1 bể"],
                ["Nhóm 3. Thi công bể ga", "Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp dưới đường), loại bể cáp 2 đan vuông / 1 đan dọc", "Khung sắt cho bể dưới đường", "1 bể"],
                ["Nhóm 3. Thi công bể ga", "Gia công chân khung bể cáp cho loại bể cáp 2 đan vuông / 1 đan dọc", "Bộ chân khung bể", "1 bể"],
                ["Nhóm 3. Thi công bể ga", "Sản xuất nắp đan bể xây gạch hoặc đá chẻ, trên hè 1200x500x70", "Đúc đan nắp bể trên hè", "Ký_tự_đầu × Số_bể"],
                ["Nhóm 3. Thi công bể ga", "Sản xuất nắp đan bể xây gạch hoặc đá chẻ, dưới đường 1200x500x90", "Đúc đan nắp bể dưới đường", "Ký_tự_đầu × Số_bể"],
                ["Nhóm 3. Thi công bể ga", "Xây bể cáp thông tin (bể 2 nắp đan vuông / 1 đan dọc) bằng gạch chỉ trên hè/dưới đường 1 tầng ống", "Xây bể gạch chỉ", "1 bể"],
                ["Nhóm 3. Thi công bể ga", "Lắp đặt cấu kiện đối với bể 1 tầng cống. Loại nắp đan 1 đan dọc / 2 đan vuông", "Lắp nắp đan bể", "1 bể"],
                ["Nhóm 3. Thi công bể ga", "Xây lắp Ganivo nắp bê tông 400x400 trên hè / dưới đường", "Trọn gói hố ga Ganivo", "1 ganivo"],
                ["Nhóm 4. Công việc khác", "Vận chuyển đất bằng ôtô tự đổ 5 tấn trong phạm vi <= 1000m, đất cấp II / cấp III", "Vận chuyển đất thừa ra bãi thải", "(Đào + Phá - Lấp) / 100"],
                ["Nhóm 4. Công việc khác", "Hoàn trả mặt hè gạch Terazzo", "Lát gạch Terazzo", "R_miệng × L_rãnh"],
                ["Nhóm 4. Công việc khác", "Hoàn trả bê tông nền, đá 1x2, vữa BT M150 (hè lát gạch, đá, BT bảo vệ ống...)", "Lót móng hè / móng ống", "((R_miệng_lớp + R_đáy_lớp) / 2) × Dày_lớp × L_rãnh"],
                ["Nhóm 4. Công việc khác", "Bê tông mặt đường, đá 1x2 - Chiều dày mặt đường ≤25cm, vữa BT M250", "Bề mặt bê tông đường", "((R_miệng_lớp + R_đáy_lớp) / 2) × Dày_lớp × L_rãnh"],
                ["Nhóm 4. Công việc khác", "Rải cấp phối đá dăm mặt đường đá nhựa cũ. Lớp dưới 25cm / Lớp trên 18cm", "Đá dăm hoàn trả", "((R_miệng_lớp + R_đáy_lớp) / 2) × Dày_lớp × L_rãnh"],
                ["Nhóm 4. Công việc khác", "Tưới nhũ tương nhựa lót tiêu chuẩn 1,1kg/m2 thi công - nhũ tương nhựa - tưới thủ công", "Tưới nhũ tương nhựa lót", "S_miệng / 10"],
                ["Nhóm 4. Công việc khác", "Rải thảm bê tông asphan bảo vệ mặt đường. Hạt trung dày 7cm / Hạt mịn dày 5cm", "Trải nhựa bề mặt Asphalt", "S_miệng / 100"],
                ["Nhóm 4. Công việc khác", "Tưới nhựa lót hoặc nhựa dính bám mặt đường, tiêu chuẩn 0,5kg/m2 - nhũ tương nhựa - tưới thủ công", "Tưới dính bám", "S_miệng / 10"]
            ]


            # --- XỬ LÝ BẢNG BỂ/GA ---
            for index, row in edited_df_be.iterrows():
                try:
                    row_v_dao_be = 0
                    row_v_pha_do_be = 0
                    row_v_backfill_be = 0
                    loai_be = clean_excel_value(row.get("Loại bể", ""))
                    if not loai_be or loai_be == "Không có": continue

                    spec = DB_BE_SPECS.get(loai_be)
                    if not spec: continue

                    vi_tri = clean_excel_value(row.get("Vị trí bể", f"Bể {index+1}"))
                    cap_dat = row.get("Cấp đất", 3)
                    sau_do = float(row.get("Sâu bể (Đo)", 0))

                    dai_bi = spec["dai"] + 2 * spec["flange"]
                    rong_bi = spec["rong"] + 2 * spec["flange"]
                    S_bi = dai_bi * rong_bi
                    Chu_vi_bi = 2 * (dai_bi + rong_bi)
                    cao_day = spec["cao_day"]

                    # --- LẤY THÔNG TIN KẾT CẤU ---
                    kc_be = clean_excel_value(row.get("Kết cấu bể/ga", "")).upper()

                    # Xác định cao độ phá dỡ (phá dỡ mặt đường)
                    h_pha_do_be = 0.0
                    if "AL" in kc_be: h_pha_do_be = 0.12
                    elif "ĐBT" in kc_be: h_pha_do_be = 0.20
                    elif "HBT" in kc_be: h_pha_do_be = 0.10
                    elif any(x in kc_be for x in ["TE", "ĐX", "GN"]): h_pha_do_be = 0.05
                    elif "BLOCK" in kc_be: h_pha_do_be = 0.06

                    # Chiều sâu đào đất thực tế = (Sâu đo + Cao đáy) - Kết cấu phá dỡ
                    h_dao_thuc_be = max(0, (sau_do + cao_day) - h_pha_do_be)
                    v_be_dao = S_bi * h_dao_thuc_be

                    # Xác định hạng mục đào tương tự rãnh
                    # Dùng tổng chiều sâu ban đầu để phân loại định mức (<=1m hoặc <=2m)
                    tong_sau_check = sau_do + cao_day

                    if str(cap_dat) == "2" or cap_dat == 2:
                        ten_dao = "Đào đất rãnh cáp đặt ống, bệ POP, Giá đỡ hộp. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp II"
                    elif str(cap_dat) == "3" or cap_dat == 3:
                        if tong_sau_check <= 1.0:
                            ten_dao = "Đào đất rãnh cáp đặt ống. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp III"
                        else:
                            ten_dao = "Đào đất rãnh cáp, hố ga, hố trồng cột. Chiều rộng rãnh đào <=3m, sâu <=2m. Đất cấp III"
                    else:
                        ten_dao = f"Đào đất cấp {cap_dat} (Bể)"

                    if h_pha_do_be > 0:
                        dien_giai_be = f"({f3(dai_bi)} * {f3(rong_bi)}) * ({f3(sau_do)} + {f3(cao_day)} - {f3(h_pha_do_be)})"
                    else:
                        dien_giai_be = f"({f3(dai_bi)} * {f3(rong_bi)}) * ({f3(sau_do)} + {f3(cao_day)})"

                    V_dao_be = round(v_be_dao, 3)
                    row_v_dao_be = V_dao_be
                    all_results.append({
                        "Nhóm": "1. Phá dỡ nền tuyến",
                        "Tuyến/Đoạn": f"Bể {vi_tri}",
                        "Hạng mục": ten_dao,
                        "ĐVT": "m3",
                        "Diễn giải": dien_giai_be,
                        "Khối lượng": V_dao_be
                    })

                    # --- TÍNH ĐẮP ĐẤT CHO BỂ GA ---
                    # h_backfill = sâu đo - h_pha_do
                    h_backfill = max(0, sau_do - h_pha_do_be)
                    S_well = spec["dai"] * spec["rong"]
                    v_dap_be = (S_bi - S_well) * h_backfill

                    if v_dap_be > 0:
                        row_v_backfill_be += v_dap_be
                        all_results.append({
                            "Nhóm": "3. Thi công bể",
                            "Tuyến/Đoạn": f"Bể {vi_tri}",
                            "Hạng mục": "Đắp đất xung quanh thành bể, xung quanh tủ POP…, độ chặt yêu cầu K=0,95",
                            "ĐVT": "m3",
                             "Diễn giải": f"({f3(dai_bi)} * {f3(rong_bi)} - {f3(spec['dai'])} * {f3(spec['rong'])}) * ({f3(sau_do)} - {f3(h_pha_do_be)})",
                            "Khối lượng": round(v_dap_be, 3)
                        })

                    # --- CÁC HẠNG MỤC PHỤ TRỢ BỂ (KHUNG, NẮP, GANIVO) ---
                    def add_be_sub_item(name, dvt, kl, dg):
                        all_results.append({
                            "Nhóm": "3. Thi công bể", "Tuyến/Đoạn": f"Bể {vi_tri}",
                            "Hạng mục": name, "ĐVT": dvt, "Diễn giải": dg, "Khối lượng": kl
                        })

                    # 1-4. Gia công khung bể
                    if loai_be == "2VH":
                        add_be_sub_item("Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp trên hè), loại bể cáp 2 đan vuông", "bể", 1, "1")
                    elif loai_be == "1DH":
                        add_be_sub_item("Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp trên hè), loại bể cáp 1 đan dọc", "bể", 1, "1")
                    elif loai_be == "2VD":
                        add_be_sub_item("Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp dưới đường), loại bể cáp 2 đan vuông", "bể", 1, "1")
                    elif loai_be == "1DD":
                        add_be_sub_item("Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp dưới đường), loại bể cáp 1 đan dọc", "bể", 1, "1")

                    # 5-6. Gia công chân khung (Cho loại 1 đan và 2 đan)
                    if loai_be in ["2VD", "2VH"]:
                        add_be_sub_item("Gia công chân khung bể cáp cho loại bể cáp 2 đan vuông", "bể", 1, "1")
                    elif loai_be in ["1DD", "1DH"]:
                        add_be_sub_item("Gia công chân khung bể cáp cho loại bể cáp 1 đan dọc", "bể", 1, "1")

                    # 7-8. Sản xuất nắp đan (1200x500x70) - Lấy ký tự đầu tiên của mã bể (Chỉ tính cho bể hè)
                    if loai_be in ["1DH", "2VH", "3VH"]:
                        try:
                            num_lids = int(loai_be[0])
                            add_be_sub_item("Sản xuất nắp đan bể xây gạch hoặc đá chẻ, trên hè 1200x500x70", "nắp đan", num_lids, str(num_lids))
                        except: pass

                    # Bổ sung theo yêu cầu mới
                    # 1. Sản xuất nắp đan dưới đường 1200x500x90
                    if loai_be in ["1DD", "2VD", "3VD"]:
                        try:
                            num_lids = int(loai_be[0])
                            add_be_sub_item("Sản xuất nắp đan bể xây gạch hoặc đá chẻ, dưới đường 1200x500x90", "nắp đan", num_lids, str(num_lids))
                        except: pass

                    # 2-5. Xây bể cáp thông tin bằng gạch chỉ (1 tầng ống)
                    if loai_be == "2VH":
                        add_be_sub_item("Xây bể cáp thông tin (bể 2 nắp đan vuông) bằng gạch chỉ trên hè 1 tầng ống", "bể", 1, "1")
                    elif loai_be == "1DH":
                        add_be_sub_item("Xây bể cáp thông tin (bể 1 nắp đan dọc) bằng gạch chỉ trên hè 1 tầng ống", "bể", 1, "1")
                    elif loai_be == "2VD":
                        add_be_sub_item("Xây bể cáp thông tin (bể 2 nắp đan vuông) bằng gạch chỉ dưới đường 1 tầng ống", "bể", 1, "1")
                    elif loai_be == "1DD":
                        add_be_sub_item("Xây bể cáp thông tin (bể 1 nắp đan dọc) bằng gạch chỉ dưới đường 1 tầng ống", "bể", 1, "1")

                    # 6-7. Lắp đặt cấu kiện đối với bể 1 tầng cống
                    if loai_be in ["1DD", "1DH"]:
                        add_be_sub_item("Lắp đặt cấu kiện đối với bể 1 tầng cống. Loại nắp đan 1 đan dọc", "bể", 1, "1")
                    elif loai_be in ["2VD", "2VH"]:
                        add_be_sub_item("Lắp đặt cấu kiện đối với bể 1 tầng cống. Loại nắp đan 2 đan vuông", "bể", 1, "1")

                    # 9-10. Ganivo
                    if loai_be == "GH400":
                        add_be_sub_item("Xây lắp Ganivo nắp bê tông 400x400 trên hè", "ganivo", 1, "1")
                    elif loai_be == "GD400":
                        add_be_sub_item("Xây lắp Ganivo nắp bê tông 400x400 dưới đường", "ganivo", 1, "1")

                    # --- TÍNH PHÁ DỠ & CẮT CHO BỂ GA ---
                    chu_thich_bi = f"{loai_be}: {f3(dai_bi)}m x {f3(rong_bi)}m"
                    row_v_pha_do_be = 0.0
                    if h_pha_do_be > 0:
                        row_v_pha_do_be += S_bi * h_pha_do_be

                    # 1. Cắt mặt đường/hè
                    ten_cat_be = ""
                    if "HBT" in kc_be or any(x in kc_be for x in ["TE", "ĐX", "GN"]):
                        ten_cat_be = "Cắt mặt hè các loại"
                    elif "ĐBT" in kc_be or "AL" in kc_be:
                        ten_cat_be = "Cắt mặt đường (BTXM 20cm, Asphalt)"

                    if ten_cat_be:
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": f"Bể {vi_tri}", "Hạng mục": ten_cat_be,
                            "ĐVT": "100m", "Diễn giải": f"2 * ({f3(dai_bi)} + {f3(rong_bi)}) / 100",
                            "Khối lượng": round(Chu_vi_bi / 100, 3)
                        })

                    # 2. Phá dỡ
                    if "AL" in kc_be:
                        # Asphalt: Phá nhựa (m3) + Cắt
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": f"Bể {vi_tri}", "Hạng mục": "Phá dỡ kết cấu mặt đường bê tông Asphalt",
                            "ĐVT": "m3", "Diễn giải": f"({f3(dai_bi)} * {f3(rong_bi)}) * 0.12",
                            "Khối lượng": round(S_bi * 0.12, 3)
                        })
                    elif "ĐBT" in kc_be:
                        # Đường BT: Phá BT (m3)
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": f"Bể {vi_tri}", "Hạng mục": "Phá dỡ kết cấu bê tông không cốt thép bằng búa căn",
                            "ĐVT": "m3", "Diễn giải": f"({f3(dai_bi)} * {f3(rong_bi)}) * 0.2",
                            "Khối lượng": round(S_bi * 0.20, 3)
                        })
                    elif "HBT" in kc_be:
                        # Hè BT: Phá BT (m3)
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": f"Bể {vi_tri}", "Hạng mục": "Phá dỡ kết cấu bê tông không cốt thép bằng búa căn",
                            "ĐVT": "m3", "Diễn giải": f"({f3(dai_bi)} * {f3(rong_bi)}) * 0.1",
                            "Khối lượng": round(S_bi * 0.10, 3)
                        })
                    elif any(x in kc_be for x in ["TE", "ĐX", "GN"]) or "BLOCK" in kc_be:
                        # Terazzo / Block: Phá gạch (m2)
                        ten_pha_be = "Phá dỡ nền hè gạch Block bằng thủ công" if "BLOCK" in kc_be else "Phá dỡ nền hè các loại (Gạch giả đá,Terazzo, đá xanh, hạ long, Ceramic)"
                        all_results.append({
                            "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": f"Bể {vi_tri}",
                            "Hạng mục": ten_pha_be,
                            "ĐVT": "m2", "Diễn giải": f"{f3(dai_bi)} * {f3(rong_bi)}",
                            "Khối lượng": round(S_bi, 3)
                        })
                        # Chỉ Phá lớp đệm BT (m3) nếu là Terazzo
                        if any(x in kc_be for x in ["TE", "ĐX", "GN"]):
                            all_results.append({
                                "Nhóm": "1. Phá dỡ nền tuyến", "Tuyến/Đoạn": f"Bể {vi_tri}", "Hạng mục": "Phá dỡ kết cấu bê tông không cốt thép bằng búa căn",
                                "ĐVT": "m3", "Diễn giải": f"({f3(dai_bi)} * {f3(rong_bi)}) * 0.08",
                                "Khối lượng": round(S_bi * 0.08, 3)
                            })
                            # row_v_pha_do_be += S_bi * 0.08 (Bỏ theo yêu cầu chỉ tính đào + phá gạch hè)

                    # --- TÍNH VẬN CHUYỂN BỂ GA ---
                    v_vc_be = row_v_dao_be + row_v_pha_do_be - row_v_backfill_be
                    if v_vc_be > 0:
                        cap_dat_be = row.get("Cấp đất", 3)
                        ten_vc_be = "Vận chuyển đất bằng ôtô tự đổ 5 tấn trong phạm vi <= 1000m, đất cấp II" if str(cap_dat_be) == "2" or cap_dat_be == 2 else "Vận chuyển đất bằng ôtô tự đổ 5 tấn trong phạm vi <= 1000m, đất cấp III"
                        all_results.append({
                            "Nhóm": "4. Công việc khác", "Tuyến/Đoạn": f"Bể {vi_tri}",
                            "Hạng mục": ten_vc_be,
                            "ĐVT": "100m3", "Diễn giải": f"({f3(row_v_dao_be)} + {f3(row_v_pha_do_be)} - {f3(row_v_backfill_be)}) / 100",
                            "Khối lượng": round(v_vc_be / 100, 4)
                        })

                except Exception as e:
                    st.warning(f"Lỗi tính toán bể tại dòng {index+1}: {e}")

            res_df = pd.DataFrame(all_results)
            if not res_df.empty:
                res_df["Cảnh báo thi công"] = res_df["Tuyến/Đoạn"].map(tuyen_warnings).fillna("")

            summary_df = create_grouped_report(all_results)

            st.success("✅ Tính toán bóc tách thành công!")

            if tuyen_warnings:
                with st.expander("⚠️ XEM CÁC CẢNH BÁO THI CÔNG NGẦM (THIẾU SÂU)"):
                    for t_name, t_warn in tuyen_warnings.items():
                        st.warning(f"**Tuyến '{t_name}'**: {t_warn}")

            st.markdown("#### 1. Bảng Tổng Hợp Khối Lượng (Grouped)")

            def highlight_groups(row):
                nhom = str(row['Nhóm'])
                if "0. Vật tư" in nhom:
                    return ['background-color: rgba(173, 216, 230, 0.15)'] * len(row)
                elif "1. Phá dỡ" in nhom:
                    return ['background-color: rgba(255, 182, 193, 0.15)'] * len(row)
                elif "2. Thi công" in nhom:
                    return ['background-color: rgba(144, 238, 144, 0.15)'] * len(row)
                elif "3. Thi công bể" in nhom:
                    return ['background-color: rgba(255, 255, 224, 0.15)'] * len(row)
                elif "4. Công việc" in nhom:
                    return ['background-color: rgba(221, 160, 221, 0.15)'] * len(row)
                return [''] * len(row)

            if not summary_df.empty:
                summary_df.insert(0, 'STT', range(1, len(summary_df) + 1))
                # Định dạng hiển thị: 3 số lẻ, nếu là số nguyên thì không hiện số lẻ
                def fmt_kl(v):
                    if pd.isna(v): return ""
                    return f"{v:g}" if float(v) == int(float(v)) else f"{float(v):.3f}"

                st.dataframe(
                    summary_df.style.apply(highlight_groups, axis=1).format({"Khối lượng": fmt_kl}),
                    use_container_width=True,
                    hide_index=True,
                    height=600
                )
            else:
                st.info("Không có dữ liệu tổng hợp.")

            # st.markdown("#### 2. Bảng Chi Tiết Từng Tuyến")
            if not res_df.empty:
                res_df.insert(0, 'STT', range(1, len(res_df) + 1))
                # st.dataframe(res_df.style.apply(highlight_groups, axis=1), use_container_width=True, hide_index=True)
            # else:
            #     st.dataframe(res_df, use_container_width=True, hide_index=True)

            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                workbook = writer.book
                header_fmt = workbook.add_format({'bold': True, 'bg_color': '#D7E4BC', 'border': 1, 'align': 'center', 'valign': 'vcenter'})
                cell_wrap = workbook.add_format({'border': 1, 'text_wrap': True, 'valign': 'top'})
                cell_nowrap = workbook.add_format({'border': 1, 'text_wrap': False, 'valign': 'top'})

                def setup_ws(ws, df, sheet_name):
                    (max_row, max_col) = df.shape
                    ws.autofilter(0, 0, max_row, max_col)
                    for i, col in enumerate(df.columns):
                        # Tính chiều rộng sơ bộ
                        content_len = df[col].astype(str).map(len).max()
                        header_len = len(str(col))
                        width = min(max(content_len, header_len) + 3, 70)

                        # Rule: Wrap text cho tất cả trừ 'Diễn giải' của sheet Tong_Hop
                        fmt = cell_wrap
                        if sheet_name == 'Tong_Hop' and col == 'Diễn giải':
                            fmt = cell_nowrap
                            width = 100 # Cho rộng hơn vì không wrap

                        ws.set_column(i, i, width, fmt)
                        # Ghi đè header cho đẹp
                        ws.write(0, i, col, header_fmt)

                # 1. Trang đầu vào Tuyến
                edited_df.to_excel(writer, sheet_name='Data_Dau_Vao_Tuyen', index=False)
                setup_ws(writer.sheets['Data_Dau_Vao_Tuyen'], edited_df, 'Data_Dau_Vao_Tuyen')

                # 2. Trang đầu vào Bể ga
                edited_df_be.to_excel(writer, sheet_name='Data_Dau_Vao_Be', index=False)
                setup_ws(writer.sheets['Data_Dau_Vao_Be'], edited_df_be, 'Data_Dau_Vao_Be')

                # 3. Trang tổng hợp
                if not summary_df.empty:
                    summary_df.to_excel(writer, sheet_name='Tong_Hop', index=False)
                    setup_ws(writer.sheets['Tong_Hop'], summary_df, 'Tong_Hop')

                # 4. Trang chi tiết
                res_df.to_excel(writer, sheet_name='Chi_Tiet_Tuyen', index=False)
                setup_ws(writer.sheets['Chi_Tiet_Tuyen'], res_df, 'Chi_Tiet_Tuyen')

                # 5. Trang phương pháp tính
                df_meth = pd.DataFrame(methodology_data, columns=["Nhóm", "Hạng mục báo cáo", "Diễn giải chi tiết", "Công thức tính toán"])
                df_meth.to_excel(writer, sheet_name='Huong_Dan_Phuong_Phap_Tinh', index=False)
                setup_ws(writer.sheets['Huong_Dan_Phuong_Phap_Tinh'], df_meth, 'Huong_Dan_Phuong_Phap_Tinh')

                writer.sheets['Huong_Dan_Phuong_Phap_Tinh'].freeze_panes(1, 0)

            # Lưu vào session state để không bị mất khi rerun
            st.session_state.report_data = output.getvalue()

    if "report_data" in st.session_state:
        with col_btn2:
            st.download_button(
                label="📥 Tải Báo Cáo Excel (.xlsx)",
                data=st.session_state.report_data,
                file_name="Bao_Cao_HaTangNgam_Final.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                use_container_width=True
            )

with tab2:
    col_head1, col_head2 = st.columns([2, 1])
    with col_head1:
        st.markdown("### 🔍 Tra Cứu Thông Số Chuẩn")
    with col_head2:
        # Nút xuất danh sách kết cấu
        db_xlsx = get_db_export_excel()
        st.download_button(
            label="📥 Xuất danh sách tất cả kết cấu (Excel)",
            data=db_xlsx,
            file_name="Danh_sach_ket_cau_HE_THONG.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    with st.expander("1. Thông số Bể Cáp/Ga (Khấu trừ) - Bấm để mở rộng", expanded=False):
        # Tái cấu trúc Dictionary bể để hiển thị theo dạng nhiều cột
        be_data = {}
        for k, v in DB_BE.items():
            if k == "Không có": continue
            loai_be = k.split(" (")[0]
            huong = "Dọc" if "Dọc" in k else "Ngang"

            if loai_be not in be_data:
                spec = DB_BE_SPECS.get(loai_be, {})
                be_data[loai_be] = {
                    "Loại bể/Ga": loai_be,
                    "Dài bể": f"{spec.get('dai', 0):.3f}",
                    "Rộng bể": f"{spec.get('rong', 0):.3f}",
                    "Cao đáy bể": f"{spec.get('cao_day', 0):.3f}",
                    "Sâu tối thiểu": f"{spec.get('h_min', 0):.2f}" if spec.get('h_min') else "-",
                    "Sâu tối đa": f"{spec.get('h_max', 0):.2f}" if spec.get('h_max') else "-",
                    "Dọc (Bì)": "-",
                    "Ngang (Bì)": "-",
                    "Dọc (Lòng)": "-",
                    "Ngang (Lòng)": "-"
                }

            if huong == "Dọc":
                be_data[loai_be]["Dọc (Bì)"] = f"{v['bi']:.3f}"
                be_data[loai_be]["Dọc (Lòng)"] = f"{v['long']:.3f}"
            else:
                be_data[loai_be]["Ngang (Bì)"] = f"{v['bi']:.3f}"
                be_data[loai_be]["Ngang (Lòng)"] = f"{v['long']:.3f}"

        df_be = pd.DataFrame(list(be_data.values()))

        st.dataframe(
            df_be,
            hide_index=True,
            use_container_width=True,
            height=400
        )
        st.info("💡 **Ghi chú:** Chưa có hạ độ sâu")

    st.markdown("#### 2. Thông số Kết Cấu Rãnh & Giả lập")

    col_sel1, col_sel2, col_sel3 = st.columns(3)

    with col_sel3:
        loai_kc_chon = st.selectbox("Chọn xem loại kết cấu (Drop-down để chọn):", options=["Asphalt", "Hè bê tông", "Đường bê tông", "TE, ĐX, GN", "Đất cấp 2", "Đất cấp 3", "Block_KC_B1"])

    noi_options = ["Bể - Bể", "Ganivo - Ganivo, Bể"]
    if loai_kc_chon == "Đất cấp 3":
        noi_options = ["Bể - Bể", "Ganivo - Ganivo, Bể"]
    elif loai_kc_chon == "Block_KC_B1":
        noi_options = ["Bể - Bể", "Ganivo - Ganivo, Bể"]

    with col_sel2:
        # Nếu đang là Đất cấp 2 thì mặc định chọn Ganivo
        idx_noi = 1 if len(noi_options) > 1 and loai_kc_chon == "Đất cấp 2" else 0
        noi_tu_chon = st.selectbox("Nối từ:", options=noi_options, index=idx_noi)

    ong_options = [1, 2, 3]
    if loai_kc_chon == "Đất cấp 2" and noi_tu_chon == "Ganivo - Ganivo, Bể":
        ong_options = [1, 2]
    elif loai_kc_chon == "Đất cấp 2" and noi_tu_chon == "Bể - Bể":
        ong_options = [2, 3]
    elif loai_kc_chon == "Đất cấp 3" and noi_tu_chon == "Ganivo - Ganivo, Bể":
        ong_options = [1]
    elif loai_kc_chon == "Đất cấp 3" and noi_tu_chon == "Bể - Bể":
        ong_options = [2]
    elif loai_kc_chon == "Block_KC_B1" and noi_tu_chon == "Ganivo - Ganivo, Bể":
        ong_options = [1, 2]
    elif loai_kc_chon == "Block_KC_B1" and noi_tu_chon == "Bể - Bể":
        ong_options = [2, 3]
    elif loai_kc_chon == "Asphalt" and noi_tu_chon == "Ganivo - Ganivo, Bể":
        ong_options = [1, 2]
    elif loai_kc_chon in ["Hè bê tông", "Đường bê tông", "TE, ĐX, GN"] and noi_tu_chon == "Ganivo - Ganivo, Bể":
        ong_options = [1, 2]
    elif loai_kc_chon in ["Hè bê tông", "TE, ĐX, GN", "Asphalt"] and noi_tu_chon == "Bể - Bể":
        ong_options = [1, 2, 3, 4]

    with col_sel1:
        so_ong_chon = st.selectbox("Chọn số ống trong rãnh:", options=ong_options, index=0)

    selected_kc = f"{loai_kc_chon} {so_ong_chon} ống ({noi_tu_chon})"

    col_kc1, col_kc2 = st.columns([1, 1])

    with col_kc1:
        if selected_kc in st.session_state.db_ket_cau:
            v = st.session_state.db_ket_cau[selected_kc]
            t_fixed = sum([float(l["h"]) for l in v.get("layers", []) if str(l["h"]).lower() != "auto" and str(l["h"]).strip() != ""])
            pipe_h = 0.22 if ("3 ống" in selected_kc or "4 ống" in selected_kc) else 0.11
            h_cat_min_val = pipe_h + 0.1
            h_min = t_fixed + h_cat_min_val

            fixed_layers = [f"{float(l['h']):g}" for l in v.get("layers", []) if str(l["h"]).lower() != "auto" and str(l["h"]).strip() != ""]
            equation_str = " + ".join(fixed_layers + ["0.05", f"{pipe_h:g}", "0.05"])

            st.markdown(f"**🔹 Tên kết cấu:** `{selected_kc}` &nbsp;&nbsp;👉 <span style='color:red; font-weight:bold;'>ĐỘ SÂU ĐÀO TỐI THIỂU: {h_min:.3f} (m)</span> <span style='color:red; font-size:14px; margin-left:5px;'>(= {equation_str})</span> <span style='font-size:12px; font-style:italic; color:#888; margin-left:15px;'>* Mô phỏng độ sâu theo ống D110, tính toán báo cáo sẽ chia theo tiết diện ống thực tế</span>", unsafe_allow_html=True)

            with st.expander("Ghi đè thông số mặc định (Bấm để mở rộng)", expanded=False):
                new_w_top = st.number_input("Rộng miệng (W_top) (m):", value=float(v['W_top']), format="%.3f", key=f"wt_{selected_kc}")
                new_w_bot = st.number_input("Rộng đáy (W_bot) (m):", value=float(v['W_bot']), format="%.3f", key=f"wb_{selected_kc}")
                new_h_def = st.number_input("Tổng sâu (H) mặc định (m):", value=float(v.get('H_def', 0.91)), format="%.3f", key=f"hdef_{selected_kc}")

            st.session_state.db_ket_cau[selected_kc]["W_top"] = new_w_top
            st.session_state.db_ket_cau[selected_kc]["W_bot"] = new_w_bot
            st.session_state.db_ket_cau[selected_kc]["H_def"] = new_h_def

            st.markdown("**🔹 Cấu tạo các lớp từ trên xuống:**")
            st.caption("💡 Bạn có thể sửa tên, cao độ (h), ĐVT hoặc Thêm/Xóa dòng trực tiếp trên bảng này. Kết quả tính toán sẽ cập nhật theo bảng này.")

            df_layers = pd.DataFrame(v["layers"])
            # Convert explicitly to string to allow freely editing mixed float/string "Auto" types
            df_layers["h"] = df_layers["h"].apply(lambda x: "Auto" if str(x).lower() == "auto" else str(x))

            # Lấy danh sách tất cả tên lớp hiện có và thông số mặc định của chúng
            all_layer_names = set()
            layer_defaults = {}
            for kc_data in st.session_state.db_ket_cau.values():
                for lay in kc_data.get("layers", []):
                    name = lay.get("name")
                    if name is not None and str(name).strip() != "":
                        name_str = str(name).strip()
                        all_layer_names.add(name_str)
                        if name_str not in layer_defaults:
                            layer_defaults[name_str] = {"h": lay.get("h"), "type": lay.get("type")}

            key_editor = f"editor_{selected_kc}"
            edited_layers_df = st.data_editor(
                df_layers,
                column_config={
                    "name": st.column_config.SelectboxColumn("Tên Lớp (Mặt/Nền)", options=sorted(list(all_layer_names))),
                    "h": st.column_config.TextColumn("Dày (m)"),
                    "type": st.column_config.SelectboxColumn("ĐVT", options=["m2", "m3"])
                },
                num_rows="dynamic",
                use_container_width=True,
                hide_index=True,
                key=key_editor
            )

            # Cập nhật ngược lại session state
            new_layers = []
            need_rerun = False
            for i, row in edited_layers_df.iterrows():
                current_name = row.get("name")
                if pd.isna(current_name) or current_name is None:
                    continue

                current_name = str(current_name).strip()
                h_val = row.get("h")
                type_val = row.get("type")

                original_name = None
                if i < len(df_layers):
                    orig_n = df_layers.iloc[i].get("name")
                    if not pd.isna(orig_n) and orig_n is not None:
                        original_name = str(orig_n).strip()

                # Cập nhật giá trị mặc định nếu người dùng vừa chọn/thay đổi tên lớp
                if current_name != original_name and current_name in layer_defaults:
                    def_h = layer_defaults[current_name]["h"]
                    h_val = "Auto" if str(def_h).lower() == "auto" else str(def_h)
                    type_val = layer_defaults[current_name]["type"]
                    need_rerun = True

                if str(h_val).strip().lower() != "auto":
                    try: h_val = float(h_val)
                    except: h_val = 0.0
                else:
                    h_val = "Auto"

                new_layers.append({
                    "name": current_name,
                    "h": h_val,
                    "type": type_val
                })

            # Đảm bảo "Cát đen đầm chặt" luôn nằm dưới cùng
            bottom_layer = None
            other_layers = []
            for lay in new_layers:
                if str(lay["name"]).lower() == "cát đen đầm chặt":
                    bottom_layer = lay
                else:
                    other_layers.append(lay)

            if bottom_layer:
                new_layers = other_layers + [bottom_layer]
            else:
                new_layers = other_layers

            # Nếu thứ tự thực tế bị thay đổi (như lớp thêm mới nằm dưới Cát đen đang bị đẩy lên trên), thì cần rerun
            if len(new_layers) == len(df_layers):
                for i in range(len(new_layers)):
                    if new_layers[i]["name"] != df_layers.iloc[i].get("name"):
                        need_rerun = True
                        break
            elif len(new_layers) > len(df_layers):
                need_rerun = True

            st.session_state.db_ket_cau[selected_kc]["layers"] = new_layers
            if need_rerun:
                if key_editor in st.session_state:
                    del st.session_state[key_editor]
                st.rerun()
            st.info("Lớp cát phân rải ngậm ống sẽ được phần mềm tự động tính toán bù vào phần không gian dư kẹp giữa đáy rãnh, đường ống và lớp đáy móng đá phía trên.")


    with col_kc2:
        if selected_kc:
            disp_h = float(st.session_state.db_ket_cau[selected_kc].get('H_def', 0.91))
            st.info(f"� **Tổng sâu mô phỏng chuẩn:** {disp_h:.3f} (m) - *Lớp Cát (Auto) sẽ thay đổi để bù trừ khoảng trống*")

        svg_html = render_dynamic_svg(selected_kc)
        if svg_html:
            svg_clean = re.sub(r'>\s+<', '><', svg_html.replace('\n', ' ').replace('\r', ''))
            st.markdown(f'<div style="text-align:center; border:1px solid #444; border-radius:8px; padding:20px; background-color:#000;">{svg_clean}</div>', unsafe_allow_html=True)

# Shared methodology data
methodology_data_all = [
    ["Nhóm 0. Vật tư", "Ống nhựa D110, D61, D32 (Theo thực tế chủng loại)", "Cung cấp ống nhựa. Tính theo chiều dài rãnh thực tế sau khi đã trừ đi phần chiếm chỗ của ga/bể cáp, nhân hệ số hao hụt 1.02.", "L_ống × Số_lượng_ống × 1.02"],
    ["Quy tắc chung", "Thông số Chiều rộng (Width)", "R_miệng; R_đáy: Chiều rộng tại miệng và đáy rãnh đào (toàn rãnh).\nR_miệng_lớp; R_đáy_lớp: Chiều rộng tại đỉnh và đáy của riêng lớp vật liệu đó.\n((R_miệng_lớp + R_đáy_lớp)/2): Chiều rộng trung bình của lớp vật liệu.", "Tra cứu tại Tab 2 cho từng loại kết cấu"],
    ["Nhóm 0. Vật tư", "Quy tắc tính chiều dài (Internal)", "Phần mềm tự động trừ kích thước ga/bể ở 2 đầu tuyến dựa trên loại bể và chiều đặt (Dọc/Ngang) được chọn.", "Lrãnh = Ltâm-tâm - (Bì_bể_1/2) - (Bì_bể_2/2)\nLống = Ltâm-tâm - (Lòng_bể_1/2) - (Lòng_bể_2/2)"],

    ["Nhóm 1. Phá dỡ nền tuyến", "Cắt mặt hè các loại", "Cắt mép hè dọc theo Tuyến hoặc chu vi Bể ga", "Tuyến: L_rãnh × 2 | Bể ga: 2 × (D_bì + R_bì)"],
    ["Nhóm 1. Phá dỡ nền tuyến", "Cắt mặt đường (BTXM 20cm, Asphalt)", "Cắt mép đường dọc theo Tuyến hoặc chu vi Bể ga", "Tuyến: L_rãnh × 2 | Bể ga: 2 × (D_bì + R_bì)"],
    ["Nhóm 1. Phá dỡ nền tuyến", "Phá dỡ nền hè các loại (Gạch giả đá,Terazzo, đá xanh, hạ long, Ceramic)", "Phá lớp trang trí bề mặt vỉa hè", "Tuyến: R_miệng × L_rãnh | Bể ga: D_bì × R_bì"],
    ["Nhóm 1. Phá dỡ nền tuyến", "Phá dỡ kết cấu bê tông không cốt thép bằng búa căn", "Phá các lớp móng bê tông M150, M250", "Tuyến: ((R_miệng + R_đáy) / 2) × Dày_BT × L_rãnh | Bể ga: D_bì × R_bì × Dày_BT"],
    ["Nhóm 1. Phá dỡ nền tuyến", "Phá dỡ kết cấu mặt đường bê tông Asphalt", "Phá dỡ lớp bê tông nhựa hiện trạng", "Tuyến: R_miệng × 0.12 × L_rãnh | Bể ga: D_bì × R_bì × 0.12"],
    ["Nhóm 1. Phá dỡ nền tuyến", "Đào đất rãnh cáp đặt ống, bệ POP, Giá đỡ hộp. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp II", "Đào đất cấp 2 cho rãnh hoặc bể ga sâu <= 1m", "Tuyến: ((R_miệng + R_đáy) / 2) × H_đào × L_rãnh | Bể ga: D_bì × R_bì × (S_đo + C_đáy)"],
    ["Nhóm 1. Phá dỡ nền tuyến", "Đào đất rãnh cáp đặt ống. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp III", "Đào đất cấp 3 cho rãnh hoặc bể ga sâu <= 1m", "Tuyến: ((R_miệng + R_đáy) / 2) × H_đào × L_rãnh | Bể ga: D_bì × R_bì × (S_đo + C_đáy)"],
    ["Nhóm 1. Phá dỡ nền tuyến", "Đào đất rãnh cáp, hố ga, hố trồng cột. Chiều rộng rãnh đào <=3m, sâu <=2m. Đất cấp III", "Đào đất cấp 3 cho rãnh hoặc bể ga sâu > 1m", "Tuyến: ((R_miệng + R_đáy) / 2) × H_đào × L_rãnh | Bể ga: D_bì × R_bì × (S_đo + C_đáy)"],

    ["Nhóm 2. Thi công nền tuyến", "Lắp ống dẫn cáp, loại ống PVC F <= 114 mm, nong một đầu . Số ống tổ hợp <= 3", "Nhân công lắp đặt tổ hợp ống D110 (Bao gồm hao hụt 1.02)", "(L_ống × Số_lượng_ống × 1.02) / 100"],
    ["Nhóm 2. Thi công nền tuyến", "Lắp ống dẫn cáp, loại ống PVC F <= 60 mm, nong một đầu . Số ống tổ hợp <= 3", "Nhân công lắp đặt tổ hợp ống D61 (Bao gồm hao hụt 1.02)", "(L_ống × Số_lượng_ống × 1.02) / 100"],
    ["Nhóm 2. Thi công nền tuyến", "Phân rải và đầm nén cát tuyến ống dẫn cáp thông tin. Đầm bằng thủ công", "Lớp lót bảo vệ ống rãnh cáp", "(V_lấp_đầy - V_ống)"],
    ["Nhóm 2. Thi công nền tuyến", "Đắp đất nền móng công trình , độ chặt yêu cầu K=0,95", "Đất đắp hoàn trả rãnh cáp", "((R_miệng_lớp + R_đáy_lớp) / 2) × H_đất × L_rãnh"],

    ["Nhóm 3. Thi công bể ga", "Đắp đất xung quanh thành bể, xung quanh tủ POP…, độ chặt yêu cầu K=0,95", "Đắp đất khe hở thành bể ga", "(S_bì - S_thân) × H_đắp"],
    ["Nhóm 3. Thi công bể ga", "Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp trên hè), loại bể cáp 2 đan vuông / 1 đan dọc", "Khung sắt cho bể xây gạch", "1 bể"],
    ["Nhóm 3. Thi công bể ga", "Gia công khung bể cho bể xây gạch, xây đá (khung bể cáp dưới đường), loại bể cáp 2 đan vuông / 1 đan dọc", "Khung sắt cho bể dưới đường", "1 bể"],
    ["Nhóm 3. Thi công bể ga", "Gia công chân khung bể cáp cho loại bể cáp 2 đan vuông / 1 đan dọc", "Bộ chân khung bể", "1 bể"],
    ["Nhóm 3. Thi công bể ga", "Sản xuất nắp đan bể xây gạch hoặc đá chẻ, trên hè 1200x500x70", "Đúc đan nắp bể trên hè", "Ký_tự_đầu × Số_bể"],
    ["Nhóm 3. Thi công bể ga", "Sản xuất nắp đan bể xây gạch hoặc đá chẻ, dưới đường 1200x500x90", "Đúc đan nắp bể dưới đường", "Ký_tự_đầu × Số_bể"],
    ["Nhóm 3. Thi công bể ga", "Xây bể cáp thông tin (bể 2 nắp đan vuông / 1 đan dọc) bằng gạch chỉ trên hè/dưới đường 1 tầng ống", "Xây bể gạch chỉ", "1 bể"],
    ["Nhóm 3. Thi công bể ga", "Lắp đặt cấu kiện đối với bể 1 tầng cống. Loại nắp đan 1 đan dọc / 2 đan vuông", "Lắp nắp đan bể", "1 bể"],
    ["Nhóm 3. Thi công bể ga", "Xây lắp Ganivo nắp bê tông 400x400 trên hè / dưới đường", "Trọn gói hố ga Ganivo", "1 ganivo"],

    ["Nhóm 4. Công việc khác", "Vận chuyển đất bằng ôtô tự đổ 5 tấn trong phạm vi <= 1000m, đất cấp II / cấp III", "Vận chuyển đất thừa ra bãi thải", "(Đào + Phá - Lấp) / 100"],
    ["Nhóm 4. Công việc khác", "Hoàn trả mặt hè gạch Terazzo", "Lát gạch Terazzo", "R_miệng × L_rãnh"],
    ["Nhóm 4. Công việc khác", "Hoàn trả bê tông nền, đá 1x2, vữa BT M150 (hè lát gạch, đá, BT bảo vệ ống...)", "Lót móng hè / móng ống", "((R_miệng_lớp + R_đáy_lớp) / 2) × Dày_lớp × L_rãnh"],
    ["Nhóm 4. Công việc khác", "Bê tông mặt đường, đá 1x2 - Chiều dày mặt đường ≤25cm, vữa BT M250", "Bề mặt bê tông đường", "((R_miệng_lớp + R_đáy_lớp) / 2) × Dày_lớp × L_rãnh"],
    ["Nhóm 4. Công việc khác", "Rải cấp phối đá dăm mặt đường đá nhựa cũ. Lớp dưới 25cm / Lớp trên 18cm", "Đá dăm hoàn trả", "((R_miệng_lớp + R_đáy_lớp) / 2) × Dày_lớp × L_rãnh"],
    ["Nhóm 4. Công việc khác", "Tưới nhũ tương nhựa lót tiêu chuẩn 1,1kg/m2 thi công - nhũ tương nhựa - tưới thủ công", "Tưới nhũ tương nhựa lót", "S_miệng / 10"],
    ["Nhóm 4. Công việc khác", "Rải thảm bê tông asphan bảo vệ mặt đường. Hạt trung dày 7cm / Hạt mịn dày 5cm", "Trải nhựa bề mặt Asphalt", "S_miệng / 100"],
    ["Nhóm 4. Công việc khác", "Tưới nhựa lót hoặc nhựa dính bám mặt đường, tiêu chuẩn 0,5kg/m2 - nhũ tương nhựa - tưới thủ công", "Tưới dính bám", "S_miệng / 10"]
]

# Function to add methodology sheet to an ExcelWriter object
def add_methodology_sheet(writer):
    df_meth = pd.DataFrame(methodology_data_all, columns=["Nhóm", "Hạng mục báo cáo", "Diễn giải chi tiết", "Công thức tính toán"])
    df_meth.to_excel(writer, sheet_name='Huong_Dan_Phuong_Phap_Tinh', index=False)

    workbook = writer.book
    worksheet = writer.sheets['Huong_Dan_Phuong_Phap_Tinh']
    header_format = workbook.add_format({'bold': True, 'bg_color': '#D7E4BC', 'border': 1, 'align': 'center'})
    cell_format = workbook.add_format({'border': 1, 'text_wrap': True, 'valign': 'top'})

    for col_num, value in enumerate(df_meth.columns.values):
        worksheet.write(0, col_num, value, header_format)

    worksheet.set_column('A:A', 25, cell_format)
    worksheet.set_column('B:B', 50, cell_format)
    worksheet.set_column('C:C', 50, cell_format)
    worksheet.set_column('D:D', 40, cell_format)
    worksheet.set_column('E:Z', None, None, {'hidden': True}) # Dọn dẹp các cột thừa
    worksheet.freeze_panes(1, 0) # Cố định dòng tiêu đề

# Placeholder for tab1's Excel export logic.
# In your actual tab1 export function (e.g., generate_main_report_excel),
# you would call add_methodology_sheet(writer) like this:
#
# def generate_main_report_excel():
#     output = io.BytesIO()
#     with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
#         # ... existing sheets for tab1 ...
#         # Example: df_results.to_excel(writer, sheet_name='Ket_Qua_Tinh_Toan', index=False)
#
#         add_methodology_sheet(writer) # Add the methodology sheet
#
#     return output.getvalue()


with tab3:
    # --- NÚT XUẤT HƯỚNG DẪN (TAB 3) ---
    def get_methodology_excel():
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            add_methodology_sheet(writer) # Use the shared function

        return output.getvalue()

    col_btn1, col_btn2 = st.columns([3, 1])
    with col_btn1:
        st.markdown("### 📒 Hướng dẫn phương pháp tính toán")
    with col_btn2:
        st.download_button(
            "📥 Xuất HD (Excel)",
            get_methodology_excel(),
            "Huong_Dan_HaTangNgam.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    st.divider()
    with st.expander(" Nhóm 0. Vật tư", expanded=True):
        st.markdown("""
        | Hạng mục thực tế trên báo cáo | Diễn giải chi tiết | Công thức tính toán |
        | :--- | :--- | :--- |
        | - **Ống nhựa D110, D61, D32 <br>(Theo thực tế chủng loại)** | Cung cấp ống nhựa. Tính theo chiều dài rãnh thực tế sau khi đã trừ đi phần chiếm chỗ của ga/bể cáp, nhân hệ số hao hụt 1.02. | `L_ống × Số_lượng_ống × 1.02` |
        | 📏 **Thông số Chiều rộng (R)** | **R_miệng / R_đáy**: Miệng và đáy toàn rãnh.<br>**R_miệng_lớp / R_đáy_lớp**: Đỉnh và đáy của riêng lớp đó (từ dưới lên). | **Hạng đào đất:** Dùng `(R_miệng + R_đáy)/2`<br>**Lớp nội bộ:** Dùng `(R_miệng_lớp + R_đáy_lớp)/2` |
        | 📌 **Quy tắc tính chiều dài (L)** | Phần mềm tự động trừ kích thước ga/bể ở 2 đầu tuyến dựa trên loại bể và chiều đặt (Dọc/Ngang) được chọn. | $L_{rãnh} = L_{tâm-tâm} - \\frac{Bì\\_bể\\_1}{2} - \\frac{Bì\\_bể\\_2}{2}$<br><br>$L_{ống} = L_{tâm-tâm} - \\frac{Lòng\\_bể\\_1}{2} - \\frac{Lòng\\_bể\\_2}{2}$ |
        """, unsafe_allow_html=True)

    with st.expander("🔨 Nhóm 1. Phá dỡ nền tuyến", expanded=False):
        st.markdown("""
        | Hạng mục thực tế trên báo cáo | Diễn giải chi tiết | Công thức tính toán |
        | :--- | :--- | :--- |
        | - **Cắt mặt hè các loại** | Cắt mép hè dọc theo Tuyến hoặc chu vi Bể ga | **Tuyến:** `L_rãnh × 2`<br>**Bể ga:** `2 × (D_bì + R_bì)` |
        | - **Cắt mặt đường (BTXM 20cm, Asphalt)** | Cắt mép đường dọc theo Tuyến hoặc chu vi Bể ga | **Tuyến:** `L_rãnh × 2`<br>**Bể ga:** `2 × (D_bì + R_bì)` |
        | - **Phá dỡ nền hè các loại (Gạch giả đá,Terazzo, đá xanh, hạ long, Ceramic)** | Phá lớp trang trí bề mặt vỉa hè | **Tuyến:** `R_miệng × L_rãnh`<br>**Bể ga:** `D_bì × R_bì` |
        | - **Phá dỡ kết cấu bê tông không cốt thép bằng búa căn** | Phá các lớp móng bê tông M150, M250 | **Tuyến:** `((R_miệng + R_đáy) / 2) × Dày_BT × L_rãnh`<br>**Bể ga:** `D_bì × R_bì × Dày_BT` |
        | - **Phá dỡ kết cấu mặt đường bê tông Asphalt** | Phá dỡ lớp bê tông nhựa hiện trạng | **Tuyến:** `R_miệng × 0.12 × L_rãnh`<br>**Bể ga:** `D_bì × R_bì × 0.12` |
        | - **Đào đất rãnh cáp đặt ống, bệ POP, Giá đỡ hộp. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp II** | Đào đất cấp 2 cho rãnh hoặc bể ga sâu <= 1m | **Tuyến:** `((R_miệng + R_đáy) / 2) × H_đào × L_rãnh`<br>**Bể ga:** `D_bì × R_bì × (S_đo + C_đáy)` |
        | - **Đào đất rãnh cáp đặt ống. Chiều rộng rãnh đào <=3m, sâu <=1m. Đất cấp III** | Đào đất cấp 3 cho rãnh hoặc bể ga sâu <= 1m | **Tuyến:** `((R_miệng + R_đáy) / 2) × H_đào × L_rãnh`<br>**Bể ga:** `D_bì × R_bì × (S_đo + C_đáy)` |
        | - **Đào đất rãnh cáp, hố ga, hố trồng cột. Chiều rộng rãnh đào <=3m, sâu <=2m. Đất cấp III** | Đào đất cấp 3 cho rãnh hoặc bể ga sâu > 1m | **Tuyến:** `((R_miệng + R_đáy) / 2) × H_đào × L_rãnh`<br>**Bể ga:** `D_bì × R_bì × (S_đo + C_đáy)` |
        """, unsafe_allow_html=True)

    with st.expander("🏗️ Nhóm 2. Thi công nền tuyến", expanded=False):
        st.markdown("""
        | Hạng mục thực tế trên báo cáo | Diễn giải chi tiết | Công thức tính toán |
        | :--- | :--- | :--- |
        | - **Lắp ống dẫn cáp, loại ống PVC F <= 114 mm, nong một đầu . Số ống tổ hợp <= 3** | Nhân công lắp đặt tổ hợp ống D110 (Bao gồm hao hụt 1.02) | `(L_ống × Số_lượng_ống × 1.02) / 100` |
        | - **Lắp ống dẫn cáp, loại ống PVC F <= 60 mm, nong một đầu . Số ống tổ hợp <= 3** | Nhân công lắp đặt tổ hợp ống D61 (Bao gồm hao hụt 1.02) | `(L_ống × Số_lượng_ống × 1.02) / 100` |
        | - **Phân rải và đầm nén cát tuyến ống dẫn cáp thông tin. Đầm bằng thủ công** | Lớp lót bảo vệ ống rãnh cáp | `(V_lấp_đầy - V_ống)` |
        | - **Đắp đất nền móng công trình , độ chặt yêu cầu K=0,95** | Đất đắp hoàn trả rãnh cáp | `((R_miệng_lớp + R_đáy_lớp) / 2) × H_đất × L_rãnh` |
        """, unsafe_allow_html=True)

    with st.expander("🕳️ Nhóm 3. Thi công bể ga", expanded=False):
        st.markdown("""
        | Hạng mục thực tế trên báo cáo | Diễn giải chi tiết | Công thức tính toán |
        | :--- | :--- | :--- |
        | - **Đắp đất xung quanh thành bể, xung quanh tủ POP…, <br>độ chặt yêu cầu K=0,95** | Đắp đất khe hở thành bể ga | `(S_bì - S_thân) × H_đắp` |
        | - **Gia công khung bể cho bể xây gạch, xây đá <br>(khung bể cáp trên hè/dưới đường), <br>loại bể cáp 2 đan vuông / 1 đan dọc** | Khung sắt cho bể xây gạch | 1 bể |
        | - **Gia công chân khung bể cáp <br>cho loại bể cáp 2 đan vuông / 1 đan dọc** | Bộ chân khung cho bể | 1 bể |
        | - **Sản xuất nắp đan bể xây gạch hoặc đá chẻ, <br>trên hè 1200x500x70 / dưới đường 1200x500x90** | Đúc đan nắp bể | `Ký_tự_đầu × Số_bể` |
        | - **Xây bể cáp thông tin bằng gạch chỉ <br>trên hè/dưới đường 1 tầng ống** | Xây bể gạch chỉ | 1 bể |
        | - **Lắp đặt cấu kiện đối với bể 1 tầng cống. <br>Loại nắp đan 1 đan dọc / 2 đan vuông** | Lắp nắp đan bể | 1 bể |
        | - **Xây lắp Ganivo nắp bê tông 400x400 <br>trên hè / dưới đường** | Trọn gói hố ga | 1 ganivo |
        """, unsafe_allow_html=True)

    with st.expander("🚧 Nhóm 4. Công việc khác", expanded=False):
        st.markdown("""
        | Hạng mục thực tế trên báo cáo | Diễn giải chi tiết | Công thức tính toán |
        | :--- | :--- | :--- |
        | - **Vận chuyển đất bằng ôtô tự đổ 5 tấn <br>trong phạm vi <= 1000m, đất cấp II / cấp III** | Vận chuyển đất thừa | `(Đào + Phá - Lấp) / 100` |
        | - **Hoàn trả mặt hè gạch Terazzo** | Lát gạch Terazzo | `R_miệng × L_rãnh` |
        | - **Hoàn trả bê tông nền, đá 1x2, <br>vữa BT M150 (hè lát gạch, đá, BT bảo vệ ống...)** | Lót móng hè / móng ống | `((R_miệng_lớp + R_đáy_lớp) / 2) × Dày_lớp × L_rãnh` |
        | - **Bê tông mặt đường, đá 1x2 - <br>Chiều dày mặt đường ≤25cm, vữa BT M250** | Bề mặt bê tông | `((R_miệng_lớp + R_đáy_lớp) / 2) × Dày_lớp × L_rãnh` |
        | - **Rải cấp phối đá dăm mặt đường đá nhựa cũ. <br>Lớp dưới 25cm / Lớp trên 18cm** | Đá dăm hoàn trả | `((R_miệng_lớp + R_đáy_lớp) / 2) × Dày_lớp × L_rãnh` |
        | - **Tưới nhũ tương nhựa lót tiêu chuẩn 1,1kg/m2 thi công <br>- nhũ tương nhựa - tưới thủ công** | Tưới nhựa lót bám dính | `S_miệng / 10` |
        | - **Rải thảm bê tông asphan bảo vệ mặt đường. <br>Hạt trung dày 7cm / Hạt mịn dày 5cm** | Trải nhựa bề mặt | `S_miệng / 100` |
        | - **Tưới nhựa lót hoặc nhựa dính bám mặt đường, <br>tiêu chuẩn 0,5kg/m2 - nhũ tương nhựa - tưới thủ công** | Tưới dính bám nhựa | `S_miệng / 10` |
        """, unsafe_allow_html=True)

    st.markdown("""
    > [!NOTE]
    > **Logic Co Giãn Cấu Trúc:** Khi $H_{thực} < H_{thiết\\_kế}$, phần mềm sẽ ưu tiên giữa nguyên chiều dày các lớp bề mặt (Nhựa, Bê tông, Đá dăm) và sẽ bóp nhỏ chiều dày lớp **Đất đắp** hoặc **Cát đệm** từ dưới lên để đảm bảo rãnh khớp với thực tế.
    """)

