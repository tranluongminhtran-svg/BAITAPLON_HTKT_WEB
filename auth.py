import streamlit as st # type: ignore
import os

from PIL import Image
from excel_db import  get_user, create_session, get_user_by_session, delete_session



def init_session():

    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if "user" not in st.session_state:
        st.session_state.user = None



def login():
    with st.sidebar:
    # Kiểm tra file có tồn tại không trước khi mở
        logo_path = "logo.png"
        if os.path.exists(logo_path):
            try:
                img = Image.open(logo_path)
                st.image(img, use_container_width=True)
            except Exception:
                # Nếu file lỗi/hỏng thì hiện khung thay thế, không để app bị crash
                st.error("Lỗi định dạng ảnh logo")
        else:
            # Nếu không tìm thấy file, hiện khung đỏ thông báo thay vì văng app
            st.markdown(
                """
                <div style="border: 2px dashed #FF4B4B; padding: 20px; text-align: center; border-radius: 10px;">
                    <span style="color: #FF4B4B;">Chưa có file logo.jpg</span>
                </div>
                """, unsafe_allow_html=True
            )

    # 2. Dòng chữ đều nhau, cùng màu xanh, không viền, không nền
        st.markdown(
            """
            <div style="text-align: center; margin-top: 20px; padding: 0 10px;">
                <h3 style="
                    color: #0056b3;
                    font-size: 2.0rem; 
                    font-weight: 700; 
                    line-height: 1.5;
                    margin: 0;
                    text-transform: uppercase;
                ">
                    Hệ thống quản lý công việc<br>
                    Phòng HTKH - VIP
                </h3>
            </div>
            <div style="text-align: center; margin-top: 40px;">
                <p style="color: #0056b3; font-size: 0.8rem; opacity: 0.8;">
                    ©2026 HTKH VIP - Trung tâm Hạ tầng <br>VNPT TP.HCM
                </p>
            </div>
            """, 
            unsafe_allow_html=True
        )
# ---------------------------------------

    st.title("🔐 Đăng nhập hệ thống")
    with st.form("login_form"):

        username = st.text_input("Tài khoản")
        password = st.text_input("Mật khẩu", type="password")
        submit = st.form_submit_button("Đăng nhập")

        if submit:
            if not username or not password:
                st.warning("Nhập đầy đủ tài khoản và mật khẩu")

            else:
                user = get_user(username,password)

                if user:
                    session_id = create_session(user["id"],user["name"])

                    st.session_state.logged_in = True
                    st.session_state.user = user
                    st.session_state.session_id = session_id

                    st.query_params["session_id"]=session_id

                    st.success("Đăng nhập thành công")
                    st.rerun()

                else:
                    st.error("Sai tài khoản hoặc mật khẩu")
                    


def require_login():
    init_session()

    # Lấy session_id từ 2 nguồn
    sid_state = st.session_state.get("session_id")
    sid_url = st.query_params.get("session_id")

    # TRƯỜNG HỢP 1: Vừa F5 hoặc vừa chuyển trang (State mất nhưng URL còn)
    if not sid_state and sid_url:
        user = get_user_by_session(sid_url)
        if user:
            st.session_state.logged_in = True
            st.session_state.user = user
            st.session_state.session_id = sid_url
            return # Khôi phục thành công
        else:
            st.query_params.clear()

    # TRƯỜNG HỢP 2: Đang dùng bình thường (State còn nhưng URL bị mất do switch_page)
    if sid_state and not sid_url:
        st.query_params["session_id"] = sid_state

    # TRƯỜNG HỢP 3: Không có cái nào -> Bắt đăng nhập
    if not st.session_state.get("logged_in"):
        login()
        st.stop()
        
        
        
# ===== LOGOUT =====
def logout():
    session_id = st.session_state.get("session_id")

    if session_id:
        delete_session(session_id)

    st.query_params.clear()   # xoá URL
    st.session_state.clear()
    st.rerun()