import glob
import os
import re
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Hệ thống Tra cứu Thông tin Tiểu thương",
    layout="wide",
    page_icon=":mag:",
)

st.title("Hệ thống Tra cứu Thông tin Tiểu thương các Chợ")
st.markdown("---")


# Hàm tự động quét và đọc file Excel thông minh
@st.cache_data
def load_all_market_data():
    file_paths = glob.glob(
        "data/excel/**/*.xlsx", recursive=True
    ) + glob.glob("data/excel/**/*.xls", recursive=True)
    all_data = {}

    for path in file_paths:
        market_folder = os.path.basename(
            os.path.dirname(path)
        )  # Ví dụ: Vinh_Luong, Vinh_Phuong, Vinh_Tho
        file_name = os.path.basename(path)

        try:
            excel_file = pd.ExcelFile(path)
            for sheet_name in excel_file.sheet_names:
                try:
                    df_raw = pd.read_excel(
                        excel_file, sheet_name=sheet_name, header=None, nrows=15
                    )

                    header_row = 0
                    max_matches = 0

                    keywords = [
                        "Họ và Tên",
                        "HọvàTênTiểuThương",
                        "Họ Và Tên",
                        "Họ tên tiểu thương",
                        "Đối tượng thu dịch vụ",
                        "NgànhHàng",
                        "Ngành hàng",
                        "SốĐiệnThoại",
                        "Số điện thoại",
                        "SốCCCD",
                        "Số CCCD",
                    ]

                    for idx, row in df_raw.iterrows():
                        row_str = str(row.values)
                        matches = sum(
                            1 for kw in keywords if kw.lower() in row_str.lower()
                        )
                        if matches > max_matches:
                            max_matches = matches
                            header_row = idx

                    if max_matches == 0:
                        for idx, row in df_raw.iterrows():
                            row_str = str(row.values)
                            if "stt" in row_str.lower():
                                header_row = idx
                                break

                    df = pd.read_excel(
                        excel_file,
                        sheet_name=sheet_name,
                        header=header_row,
                        dtype=str,
                    )

                    df.columns = df.columns.astype(str).str.strip()
                    df = df.loc[
                        :, ~df.columns.str.contains("^Unnamed", na=False)
                    ]
                    df = df.dropna(how="all")

                    if not df.empty and len(df.columns) > 1:
                        key_name = (
                            f"[{market_folder}] {file_name} -> {sheet_name}"
                        )
                        df = df.fillna("").astype(str)
                        all_data[key_name] = df

                except Exception as sheet_err:
                    print(
                        f"Lỗi đọc sheet '{sheet_name}' trong file '{path}': {sheet_err}"
                    )

        except Exception as file_err:
            print(f"Lỗi mở file '{path}': {file_err}")

    return all_data


# Hàm chuẩn hóa tên cột để tránh lặp các cột cùng ý nghĩa (VD: "SốĐiệnThoại" và "Số điện thoại")
def normalize_col_name(col):
    c = col.lower().strip()
    if any(k in c for k in ["họ và tên", "họvàtên", "họ tên", "đối tượng thu"]):
        return "Họ và Tên"
    if any(k in c for k in ["điện thoại", "điệnthoại", "sdt", "sđt"]):
        return "Số điện thoại"
    if "cccd" in c or "cmnd" in c:
        return "Số CCCD"
    if any(k in c for k in ["ngành hàng", "ngànhhàng", "mặt hàng", "kinh doanh"]):
        return "Ngành hàng"
    if any(k in c for k in ["số sạp", "sạp", "ki ốt", "ki-ốt", "lô", "vị trí"]):
        return "Vị trí / Số sạp"
    return col.strip()


# Hàm tạo mã định danh duy nhất cho mỗi tiểu thương trong cùng 1 chợ
def get_person_id(row):
    cccd = ""
    sdt = ""
    name = ""

    for col, val in row.items():
        c = col.lower()
        v = str(val).strip()
        if not v or v.lower() in ["nan", "none", ""]:
            continue

        if "cccd" in c or "cmnd" in c:
            # Chỉ lấy các chữ số của CCCD
            digits = re.sub(r"\D", "", v)
            if len(digits) >= 9:
                cccd = digits
        elif any(k in c for k in ["điện thoại", "điệnthoại", "sdt", "sđt"]):
            # Chuẩn hóa SĐT bỏ số 0 đầu để so khớp (09123 -> 9123)
            digits = re.sub(r"\D", "", v).lstrip("0")
            if len(digits) >= 8:
                sdt = digits
        elif any(k in c for k in ["họ và tên", "họvàtên", "họ tên", "đối tượng thu"]):
            # Chuẩn hóa tên: viết thường, bỏ khoảng trắng thừa
            name = " ".join(v.lower().split())

    if cccd:
        return f"CCCD_{cccd}"
    if sdt:
        return f"SDT_{sdt}"
    if name:
        return f"NAME_{name}"
    return f"RAW_{hash(tuple(row.values))}"


# Tải dữ liệu
with st.spinner(
    "Đang phân tích cấu trúc và tải dữ liệu từ các file Excel..."
):
    data_dict = load_all_market_data()

if not data_dict:
    st.warning(
        "⚠️ Không tìm thấy dữ liệu. Hãy kiểm tra lại thư mục `data/excel/` đã"
        " chứa các file Excel của bạn chưa."
    )
else:
    tab1, tab2 = st.tabs(
        ["🔍 Tra cứu thông tin nhanh", "📁 Xem chi tiết theo từng bảng/sheet"]
    )

    with tab1:
        st.subheader("Tra cứu thông tin tiểu thương trên toàn bộ các chợ")
        keyword = st.text_input(
            "Nhập từ khóa tìm kiếm:",
            placeholder=(
                "Nhập Họ tên, Số điện thoại, CCCD, Số sạp, Ngành hàng (VD: tạp hóa)..."
            ),
        )

        if keyword:
            search_keywords = [keyword.strip()]
            clean_kw = keyword.strip()
            if clean_kw.isdigit():
                if clean_kw.startswith("0"):
                    search_keywords.append(clean_kw[1:])
                else:
                    search_keywords.append("0" + clean_kw)

            # Lưu kết quả đã gộp theo cấu trúc: { market_name: { person_id: { "info": {...}, "sources": [...] } } }
            grouped_results = {}
            total_unique_people = 0

            for sheet_key, df in data_dict.items():
                market_name = sheet_key.split("]")[0].replace("[", "")

                mask = df.apply(
                    lambda row: row.astype(str).str.contains(
                        "|".join([re.escape(kw) for kw in search_keywords if kw]),
                        case=False,
                        na=False,
                        regex=True,
                    )
                ).any(axis=1)

                matched_df = df[mask]
                if not matched_df.empty:
                    if market_name not in grouped_results:
                        grouped_results[market_name] = {}

                    for _, row in matched_df.iterrows():
                        pid = get_person_id(row)

                        if pid not in grouped_results[market_name]:
                            grouped_results[market_name][pid] = {
                                "info": {},
                                "sources": [],
                            }

                        # Lưu nguồn xuất hiện
                        if sheet_key not in grouped_results[market_name][pid]["sources"]:
                            grouped_results[market_name][pid]["sources"].append(sheet_key)

                        # Gộp thông tin các cột (tránh trùng lặp và bỏ qua cột STT)
                        person_info = grouped_results[market_name][pid]["info"]
                        for col_name, val in row.items():
                            val_clean = str(val).strip()
                            if (
                                col_name.lower() in ["stt", "tt", "số thứ tự"]
                                or val_clean.lower() in ["nan", "none", ""]
                            ):
                                continue

                            std_col = normalize_col_name(col_name)

                            if std_col not in person_info:
                                person_info[std_col] = val_clean
                            else:
                                # Nếu cột đã có giá trị nhưng ở bảng khác có thêm thông tin mới khác biệt (VD: có thêm ngành hàng hoặc số sạp khác)
                                existing_vals = [
                                    x.strip().lower()
                                    for x in person_info[std_col].split(" / ")
                                ]
                                if val_clean.lower() not in existing_vals:
                                    # Với SĐT/CCCD ưu tiên giữ bản có số 0 ở đầu (đầy đủ hơn)
                                    if std_col in ["Số điện thoại", "Số CCCD"] and val_clean.lstrip("0") == person_info[std_col].lstrip("0"):
                                        if len(val_clean) > len(person_info[std_col]):
                                            person_info[std_col] = val_clean
                                    else:
                                        person_info[std_col] += f" / {val_clean}"

            if grouped_results:
                total_unique_people = sum(
                    len(people) for people in grouped_results.values()
                )
                st.success(
                    f"Tìm thấy **{total_unique_people}** tiểu thương (đã lọc trùng) tại **{len(grouped_results)}** chợ cho từ khóa: **{keyword}**"
                )

                for market_name in sorted(grouped_results.keys()):
                    people_dict = grouped_results[market_name]

                    with st.expander(
                        f"🏪 {market_name.replace('_', ' ')} ({len(people_dict)} tiểu thương)",
                        expanded=True,
                    ):
                        for idx, (pid, data) in enumerate(people_dict.items()):
                            info = data["info"]
                            sources = data["sources"]

                            # Lấy tên tiểu thương làm tiêu đề thẻ nếu có
                            display_name = info.get("Họ và Tên", f"Tiểu thương {idx + 1}")
                            st.markdown(f"#### 👤 {idx + 1}. {display_name}")

                            sources_badge = " | ".join([f"`{s}`" for s in sources])
                            st.caption(f"📌 **Dữ liệu tổng hợp từ:** {sources_badge}")

                            cols = st.columns(2)
                            col_idx = 0

                            for col_name, val in info.items():
                                # Không lặp lại Họ và Tên vì đã đưa lên tiêu đề thẻ
                                if col_name == "Họ và Tên":
                                    continue

                                with cols[col_idx % 2]:
                                    st.markdown(f"**{col_name}:** {val}")
                                col_idx += 1

                            st.markdown("---")
            else:
                st.info(
                    "Không tìm thấy thông tin nào khớp với từ khóa của bạn."
                )

    with tab2:
        st.subheader("📁 Xem toàn bộ dữ liệu theo từng Chợ và Bảng biểu")

        market_list = list(
            set([k.split("]")[0].replace("[", "") for k in data_dict.keys()])
        )
        market_list.sort()

        col_m1, col_m2 = st.columns(2)
        with col_m1:
            selected_market = st.selectbox("1. Chọn khu vực Chợ:", market_list)

        filtered_sheets = [
            k for k in data_dict.keys() if f"[{selected_market}]" in k
        ]

        with col_m2:
            selected_sheet = st.selectbox(
                "2. Chọn bảng dữ liệu (Sheet):", filtered_sheets
            )

        if selected_sheet:
            current_df = data_dict[selected_sheet]
            st.info(
                f"Đang hiển thị bảng: **{selected_sheet}** (Tổng số bản ghi: **{len(current_df)}**)"
            )
            st.dataframe(current_df, use_container_width=True, hide_index=True)