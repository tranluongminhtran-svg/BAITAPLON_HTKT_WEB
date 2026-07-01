import streamlit as st

from excel_db import init_excel, change_password
from auth import require_login, logout
from sidebar import show_sidebar




# =====================================================
# CẤU HÌNH
# =====================================================
st.markdown("""<style>
    [data-testid="stSidebarNav"] {display: none;}
</style>""", unsafe_allow_html=True)

st.set_page_config(
    page_title="Bài tập lớn Streamlit",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# ĐĂNG NHẬP
# =====================================================

init_excel()
require_login()


# =====================================================
# TRANG CHỦ
# =====================================================
selected = show_sidebar()
st.title("🏠 TRANG CHỦ")
st.write(f"Xin chào: **{st.session_state.user['name']}**")
st.write(f"Mã nhân viên: **{st.session_state.user['id']}**")


# Đổi mật khẩu
st.markdown("---")
st.markdown("## 🔐 Đổi mật khẩu")

with st.form("change_pw_form"):
    old_password = st.text_input("Mật khẩu cũ", type="password")
    new_password = st.text_input("Mật khẩu mới", type="password")
    confirm_password = st.text_input("Xác nhận mật khẩu mới", type="password")

    if st.form_submit_button("Đổi mật khẩu"):
        if new_password != confirm_password:
            st.error("Mật khẩu xác nhận không khớp")
        else:
            if change_password(old_password, new_password):
                st.success("Đổi mật khẩu thành công")
            else:
                st.error("Mật khẩu cũ không đúng")
