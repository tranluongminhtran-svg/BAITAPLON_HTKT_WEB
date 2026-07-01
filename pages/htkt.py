import streamlit as st # type: ignore
import pandas as pd
import matplotlib.pyplot as plt # type: ignore
from datetime import datetime
import seaborn as sns # type: ignore
import io
import plotly.express as px # type: ignore


from sidebar import show_sidebar
from auth import require_login, logout
from excel_db import insert_htkt, search_htkt, load_htkt, thong_ke_thang



st.set_page_config(layout="wide")
st.markdown("""<style>
    [data-testid="stSidebarNav"] {display: none;}
</style>""", unsafe_allow_html=True)

require_login()
selected = show_sidebar()

st.title("📋 QUẢN LÝ NHẬT KÝ HTKT")
st.write(f"👤 Xin chào: **{st.session_state.user['name']}**")


# =============================
# TAB
# =============================
tab1, tab2, tab3 = st.tabs([
    "➕ Ghi mới",
    "🔍 Tra cứu",
    "📊 Thống kê"
])


# =============================
# TAB 1 : ghi mới
# =============================
with tab1:
    st.subheader("📋 Ghi nhật ký HTKT")
    col1, col2 = st.columns(2)



    with col1:

        user = st.text_input("User / Mã thuê bao")

        ktdb = st.text_input("Số KTDB")

        ttvt = st.selectbox("TTVT",
            [
                "Trung tâm Viễn thông An Lạc",
                "Trung tâm Viễn thông Bà Rịa",
                "Trung tâm Viễn thông Bến Cát",
                "Trung tâm Viễn thông Bình Chánh",
                "Trung tâm Viễn thông Châu Đức",
                "Trung Tâm Viễn thông Chợ Lớn",
                "Trung tâm Viễn thông Nhà Bè",
                "Trung tâm Viễn thông Phú Giáo",
                "Trung tâm Viễn thông Phú Mỹ",
                "Trung tâm Viễn thông Phú Nhuận",
                "Trung Tâm Viễn thông Sài Gòn",
                "Trung tâm Viễn thông Tân An Hội",
                "Trung Tâm Viễn thông Tân Bình",
                "Trung tâm Viễn thông Tân Uyên",
                "Trung tâm Viễn thông Thủ Dầu Một",
                "Trung Tâm Viễn thông Thủ Đức",
                "Trung tâm Viễn thông Vũng Tàu"
            ])

        loai = st.selectbox("Loại hình",
            [
                "SCDV",             # sửa chữa dịch vụ
                "CCDV"              # cung cấp dịch vụ
            ])

    with col2:

        noi_dung = st.selectbox("Nội dung tiếp nhận",
            [
                "FTTH IP có không ra mạng được",
                "FTTH không lấy được IP",
                "FTTH không truy cập được web",
                "FTTH XL chậm/Lag FB,Youtube,Tiktok,...",
                "FTTH XL chậm/Lag Game",
                "FTTH XL chậm/Lag zalo,viber,..",
                "MYTV xóa MAC thiết bị",
                "MYTV không lấy được IP VL1100",
                "MYTV không xem được kênh Multicast VL99",
                "MYTV xác định username/password",
                "IMS không gọi ra/vào được",
                "IMS không lấy được IP",
                "Mở port switch 1G (Cho SW)",
                "Reset port (Sw)",
                "Add đồng bộ port bằng SN (trên OLT)",
                "Đổi profile 500M/1000M (trên OLT)",
                "Reset port (trên OLT)",
                "Tìm ONT theo SLID (trên OLT)",
                "Xóa tạo lại port (trên OLT)",
                "Hướng dẫn NAT PORT"
            ])

        ket_qua = st.selectbox("Kết quả xử lý",
            [
                "Trùng IP tĩnh đã clear user đang giữ IP tĩnh của k/h",
                "Cấu hình modem chưa đúng (hướng dẫn KT kiểm tra Cấu hình default route trên modem)",
                "Đường truyền bị chêm cước (do mở chêm cước nhưng chưa reboot modem)",
                "kiểm tra modem bị lock mac, đã clear mac",
                "kiểm tra Cấu hình sai vlan Translate, đã xoá Cấu hình lại",
                "kiểm tra sai pass pppoe, hướng dẫn KT kiểm tra pass pppoe",
                "Cấp IP chậm",
                "DNS không phân giải được (tư vấn KT chỉnh lại DNS )",
                "kiểm tra website chặn IP của k/h, hướng dẫn KT ping/tracert lấy kết quả chuyển SOC2",
                "Chuyển pool ưu tiên facebook hoặc FTTH2",
                "Hướng dẫn KT ping/tracert để chuyển thông tin cho SOC2 kiểm tra định tuyến",
                "Xoá mac mytv",
                "Kiểm tra và cấu hình multicast",
                "Báo hệ thống kiểm tra cấu hình Multicast trên Mane",
                "Kiểm tra pass mytv trên Onebss",
                "Kiểm tra trên onebss xem có bị khoá cước",
                "test lab tại tổ lỗi do thiết bị đầu cuối tư vấn KT kiểm tra thiết bị",
                "test lab tại tổ lỗi hệ thống chuyển SOC2 VÀ SNOC2 xử lý",
                "test lab tại tổ lỗi do hệ thống chuyển mạch chưa chèn 088 chuyển CM xử lý",
                "Kiểm tra cấu hình Vlan IMS trên OLT",
                "Tư vấn KT kiểm tra cấu hình Vlan IMS trên ONT",
                "Báo hệ thống kiểm tra tủ OLT không cấp IP IMS",
                "Chuyển cho SOC2 VÀ Snoc2 kiểm tra định tuyến",
                "Telnet vào Sw mở port 1G",
                "Telnet vào Sw reset port",
                "Dùng công cụ add SN của modem vào Port",
                "Add SN của modem vào Port bằng AMS hoặc NCE",
                "Mở profile 500M hoặc 1G bằng AMS hoặc NCE",
                "Mở profile 500M hoặc 1G bằng AutoX",
                "Reset port bằng AMS hoặc CPE",
                "Reset port bằng AutoX",
                "Tìm ONT bằng công cụ của HTKT",
                "Tìm SN bằng Telegram",
                "Tìm SN bằng Autox",
                "Xoá/Tạo port bằng công cụ của HTKT",
                "Xoá/Tạo port bằng AMS hoặc NCE",
                "Xoá/Tạo port bằng Autox",
                "Hướng dẫn KT Nat port",
                "Utraview hướng dẫn KT Nat và kiểm tra Nat port",
                "Kiểm tra modem không gửi MAC, hướng dẫn on/off, kiểm tra cấu hình thiết bị",
                "Xoá/Tạo port bằng công cụ của HTKT",
                "Check log port"
            ])

        ghi_chu = st.text_area(
            "Ghi chú",
            height=150
        )


    col_save, col = st.columns([2,10])

    with col_save:
        if st.button("💾 Lưu", use_container_width=True):
            
            # ===== VALIDATE =====
            if not user.strip():
                st.warning("⚠️ Chưa nhập User")
                st.stop()

            if not ktdb.strip():
                st.warning("⚠️ Chưa nhập số KTĐB")
                st.stop()
            
            insert_htkt({
                "USER": user,
                "KTDB": ktdb,
                "TTVT": ttvt,
                "LOAI": loai,
                "NOI_DUNG": noi_dung,
                "KET_QUA": ket_qua,
                "GHI_CHU": ghi_chu,
                "NGUOI_TAO": st.session_state.user["name"]
            })

            st.success("✅ Lưu thành công!")




# ==================================================
# TAB 2 : TRA CỨU
# ==================================================
with tab2:

    st.subheader("🔎 Tra cứu nhật ký")

    df_all = load_htkt()

    if df_all.empty:
        st.info("Chưa có dữ liệu")
        st.stop()

    c1, c2 = st.columns(2)          # cách viết 1

    with c1:
        tu_ngay = st.date_input("Từ ngày",
            value=df_all["NGÀY NHẬP"].min().date())

    with c2:
        den_ngay = st.date_input("Đến ngày",
            value=datetime.now().date())

    hinh_thuc = st.selectbox("Hình thức tra cứu",
        [
            "1 - Tra cứu theo TTVT",
            "2 - Tra cứu theo nhân viên"
        ])

    if hinh_thuc == "1 - Tra cứu theo TTVT":
        ds = ["TẤT CẢ"] + sorted(df_all["TTVT"].dropna().unique().tolist())     # có "tất cả" sẽ load tất cả TTVT khi ko chọn cụ thể TTVT 
        value = st.selectbox("Chọn TTVT", ds)
        kieu = "TTVT"

    else:
        ds = ["TẤT CẢ"] + sorted(df_all["NHÂN SỰ"].dropna().unique().tolist())   # lấy tất cả ==> bỏ ô trống ==> loại trùng ==> chuyển sang list
        value = st.selectbox("Chọn nhân viên", ds)
        kieu = "NHAN_SU"

    col1, col2 = st.columns([1,1])      # cách viết 2

    with col1:
        tim = st.button("🔎 Tra cứu", use_container_width=True)

    with col2:
        if st.button("❌ Hủy", use_container_width=True):
            st.rerun()

    if tim:
        df = search_htkt(
            tu_ngay,
            den_ngay,
            kieu,
            value
        )

        if df.empty:
            st.warning("Không có dữ liệu")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True, height=500)

            output = io.BytesIO()       # Excel sẽ được ghi vào RAM, ko xuất file excel

            with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
                df.to_excel(writer, sheet_name="DATA", index=False)

            st.download_button(
                "📥 Xuất Excel",
                output.getvalue(),
                file_name="TraCuuHTKT.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
            
            

# ==================================================
# TAB 3 : THỐNG KÊ
# ==================================================
with tab3:

    st.subheader("📊 THỐNG KÊ NHẬT KÝ HTKT")

    c1, c2 = st.columns(2)

    with c1:
        thang = st.selectbox(
            "Chọn tháng",
            list(range(1, 13)),
            index=datetime.now().month - 1
        )

    with c2:
        df_all = load_htkt()
        
        ds_nam = sorted(df_all["NGÀY NHẬP"].dt.year.unique().tolist(), reverse=True)

        nam = st.selectbox("Chọn năm", ds_nam)

    if st.button("📊 Thống kê", use_container_width=True):

        df = thong_ke_thang(thang, nam)

        if df.empty:
            st.warning("Không có dữ liệu.")
            st.stop()


        def draw_bar(data, title):                      # hàm vẽ
            df_chart = data.reset_index()               
            df_chart.columns = ["Tên", "Số lượng"]      # tên cột
            fig = px.bar(                               # vẽ biểu đồ            
                df_chart,
                x="Số lượng",
                y="Tên",
                orientation="h",                        # vẽ ngang  
                text="Số lượng",
                title=title                             # tiêu đề
            )

            fig.update_traces(                           
                textposition="outside"                  # hiển thị số lượng đầu cột
            )

            fig.update_layout(
                height=450,
                yaxis_title="",                         # ẩn tên trục y
                xaxis_title="Số lượng"
            )

            st.plotly_chart(
                fig,
                use_container_width=True                # hiển thị biểu đồ trên streamlit
            )

        # ==========================
        # Theo TTVT
        # ==========================
        st.markdown("### 📍 Thống kê theo TTVT")
        draw_bar(
            df["TTVT"].value_counts(),
            "Theo TTVT"
        )

        # ==========================
        # Theo nhân sự
        # ==========================
        st.markdown("### 👨‍💻 Thống kê theo nhân sự")
        draw_bar(
            df["NHÂN SỰ"].value_counts(),
            "Theo nhân sự"
        )

        # ==========================
        # Theo nội dung
        # ==========================
        st.markdown("### 📋 Thống kê theo nội dung tiếp nhận")

        draw_bar(
            df["NỘI DUNG TIẾP NHẬN"].value_counts(),
            "Theo nội dung tiếp nhận"
        )

        # ==========================
        # Theo kết quả
        # ==========================
        st.markdown("### ✅ Thống kê theo kết quả xử lý")
        draw_bar(
            df["KẾT  QUẢ XỬ LÝ"].value_counts(),
            "Theo kết quả xử lý"
        )

        # ==========================
        # Theo ngày
        # ==========================
        st.markdown("### 📅 Thống kê theo ngày")
        df_ngay = (
            df.groupby(df["NGÀY NHẬP"].dt.day).size().reset_index(name="SỐ LƯỢNG")      # ngày nhập => ngày => 1 ngày sẽ có nhiều dòng => số lượng trong ngày => index
        )
        df_ngay.columns = ["NGÀY", "SỐ LƯỢNG"]

        fig = px.line(
            df_ngay,
            x="NGÀY",
            y="SỐ LƯỢNG",
            markers=True,                                                                # nối các điểm với nhau
            text="SỐ LƯỢNG",
            title=f"Số lượng tiếp nhận tháng {thang}/{nam}"
        )

        fig.update_traces(
            textposition="top center"
        )
        fig.update_layout(
            xaxis_title="Ngày",
            yaxis_title="Số lượng"
        )
        st.plotly_chart(
            fig,
            use_container_width=True
        )
        
        
        # ====================================
        # HEATMAP
        # ====================================
        st.markdown("### 🔥 Heatmap TTVT × Nội dung tiếp nhận")
        pivot = pd.pivot_table(
            df,
            index="TTVT",
            columns="NỘI DUNG TIẾP NHẬN",
            values="USER",
            aggfunc="count",
            fill_value=0                                    # khi TTVT ko có nội dung tiếp nhận sẽ thay bằng 0
        )
        fig = px.imshow(                                    # ma trận
            pivot,
            text_auto=True,                                 # hiển thị số trên từng ô
            aspect="auto",                                  # Tự động điều chỉnh kích thước ô
            color_continuous_scale="YlOrRd",                # bảng màu
            title=f"Heatmap tháng {thang}/{nam}"
        )
        fig.update_layout(
            height=650,
            xaxis_title="Nội dung tiếp nhận",
            yaxis_title="TTVT",
            coloraxis_colorbar_title="Số lượng"             # thanh màu
        )
        fig.update_xaxes(
            tickangle=-45                                    # dữ liệu quá dài sẽ nghiêng để dễ đpkc
        )
        st.plotly_chart(
            fig,
            use_container_width=True
        )