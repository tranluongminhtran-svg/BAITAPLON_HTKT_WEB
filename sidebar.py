import streamlit as st
from streamlit_option_menu import option_menu
from auth import logout

def show_sidebar():
    if "user" not in st.session_state:
        return None

    # Danh sách menu và mapping file tương ứng
    menu_options = ["Trang chủ", "Nhật ký HTKT"]
    menu_mapping = {
        "Trang chủ": "main.py",
        "Nhật ký HTKT": "pages/htkt.py"
    }

    # Khởi tạo trạng thái trang hiện tại nếu chưa có
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Trang chủ"

    with st.sidebar:
        # Tìm index của trang hiện tại để menu không bị nhảy về mặc định khi load lại
        try:
            default_idx = menu_options.index(st.session_state.current_page)
        except ValueError:
            default_idx = 0

        selected = option_menu(
            menu_title="MENU HTKH - VIP",
            options=menu_options,
            icons=["house", "file-earmark-text", ],            #icon
            menu_icon="cast",
            default_index=default_idx,
            key="menu_sidebar",
            styles={
                "container": {"padding": "5px"},

                "icon": {"font-size": "16px"},

                # CHỮ MENU (CHUNG)
                "nav-link": {
                    "font-size": "16px",
                    "padding": "8px 12px",
                    "border-radius": "8px",
                },

                # CHỈ ĐỔI MÀU - KHÔNG ĐỔI FONT
                "nav-link-selected": {
                    "background-color": "#ff4b4b",   # màu bạn thích
                    "color": "white",
                    "border-radius": "8px",
                    "font-weight": "normal", 
                },

                # TIÊU ĐỀ
                "menu-title": {
                    "font-size": "19px",
                }
            }
        )

        st.markdown("---")
        
        # Nút đăng xuất
        if st.button("🚪 Đăng xuất", use_container_width=True):
            logout()

    # Logic chuyển trang: Chỉ chuyển nếu trang được chọn khác với trang hiện tại trong session_state
    if selected != st.session_state.current_page:
        st.session_state.current_page = selected # Cập nhật trước khi chuyển các trang trên menu
        target_page = menu_mapping[selected]
        st.switch_page(target_page)

    return selected