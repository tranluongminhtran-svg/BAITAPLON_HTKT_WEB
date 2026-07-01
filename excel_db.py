import pandas as pd
import uuid
import streamlit as st # type: ignore
import plotly.express as px # type: ignore

from datetime import datetime, timedelta
from pathlib import Path
from openpyxl import load_workbook



# =====================================================
# EXCEL
# =====================================================

excel = 'database.xlsx'
sheet_user = 'users'
sheet_session = 'session'
sheet_htkt = 'htkt'


### kiểm tra file excel 
def init_excel():

    file_path = Path(excel)

    if not file_path.exists():
        print(f"❌ Không tìm thấy {excel}")
        return False      

    try:
        pd.read_excel(excel, sheet_name = sheet_user)
    except:
        print("❌ Không tìm thấy Sheet USERS")
        return False

    try:
        pd.read_excel(excel, sheet_name = sheet_session)
    except:
        print("❌ Không tìm thấy Sheet SESSION")
        return False

    # print("✅ Database hợp lệ")
    return True
    
    

# =====================================================
# ĐĂNG NHẬP
# =====================================================
def get_user(username, password):
    
    df = pd.read_excel(excel, sheet_name = sheet_user)
    
    df["TÀI KHOẢN"] = df["TÀI KHOẢN"].astype(str)
    df["MẬT KHẨU"] = df["MẬT KHẨU"].astype(str)

    user = df[(df["TÀI KHOẢN"] == username.strip()) &
              (df["MẬT KHẨU"] == password.strip())
    ]
    
    if user.empty:
        return None
    
    row = user.iloc[0]
    
    return  {
        "id": row["TÀI KHOẢN"],
        "name": row["TÊN NHÂN SỰ"]
    }
    
    
    
# =====================================================
# Tạo session : Khi đăng nhập
# =====================================================    
def create_session(user_id, user_name):
    
    today = datetime.now()
    
    df = pd.read_excel(excel, sheet_name = sheet_session)       # đọc excel
    
    # Kiểm tra tránh 1 user có nhiều session, khi session cũ chưa hết hạn
    if not df.empty:

        df["HẠN SỬ DỤNG"] = pd.to_datetime(df["HẠN SỬ DỤNG"])   # chuyển định dạng 

        # Xóa session hết hạn
        df = df[df["HẠN SỬ DỤNG"] > today]

        # Một account chỉ có 1 session
        df = df[df["TÀI KHOẢN"] != user_id]

    
    session_id = str(uuid.uuid4())                              # tạo session
    
    expire_at = today + timedelta(hours=8)                      # hết hạn sau 8h
    
    new_row = {
        "SESSION_ID" : session_id,
        "TÀI KHOẢN" : user_id,
        "NHÂN SỰ" : user_name,
        "NGÀY TẠO" : today.strftime("%Y-%m-%d %H:%M:%S"),
        "HẠN SỬ DỤNG" : expire_at.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    df.loc[len(df)] = new_row
    
    # lưu lại
    with pd.ExcelWriter(excel, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(
            writer,
            sheet_name="session",
            index=False
        )
    
    return session_id
    
  
    
# =====================================================
# Đọc session : Trường hợp khi load trang, chuyển menu khác,...
# =====================================================   
def get_user_by_session(session_id):

    if not session_id:                                      # khi ko truyền session_id
        return None

    # Đọc sheet SESSION
    df = pd.read_excel(excel, sheet_name= sheet_session)     # đọc file excel, sheet session      

    # Nếu chưa có session nào
    if df.empty:
        return None

    # Chuyển kiểu datetime
    df["HẠN SỬ DỤNG"] = pd.to_datetime(df["HẠN SỬ DỤNG"])


    # Dọn session hết hạn
    df = df[df["HẠN SỬ DỤNG"] > datetime.now()]

    # lưu lại
    with pd.ExcelWriter(excel, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(
            writer,
            sheet_name="session",
            index=False
        )

    # Lấy session
    session = df[df["SESSION_ID"] == session_id]

    # Không tìm thấy
    if session.empty:
        return None

    row = session.iloc[0]

    return {
        "id": row["TÀI KHOẢN"],
        "name": row["NHÂN SỰ"]
    }    
    
    
    
# =====================================================
# Đăng xuất 
# =====================================================    
def delete_session(session_id):

    df = pd.read_excel(excel, sheet_name= sheet_session)

    if df.empty:
        return

    # Xóa session hiện tại
    df = df[df["SESSION_ID"] != session_id]

    # lưu lại
    with pd.ExcelWriter(excel, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(
            writer,
            sheet_name="session",
            index=False
        )
    


# =====================================================
# Đổi mật khẩu
# =====================================================   

def change_password(old_pass, new_pass):
    df = pd.read_excel(excel, sheet_name=sheet_user)
    user = st.session_state.user["id"]
    
    df["TÀI KHOẢN"] = df["TÀI KHOẢN"].astype(str)
    df["MẬT KHẨU"] = df["MẬT KHẨU"].astype(str)
    
    check = (df["TÀI KHOẢN"] == user) & (df["MẬT KHẨU"] == old_pass)
    
    if not check.any():
        return False
    
    df.loc[check , "MẬT KHẨU"] = new_pass
    
    
    # lưu lại
    with pd.ExcelWriter(excel, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(
            writer,
            sheet_name="users",
            index=False
        )
        
    return True
    
    
    
# =====================================================
# HTKT - tab 1 - ghi mới
# =====================================================       
def insert_htkt(data):

    # Mở workbook
    wb = load_workbook(excel)       # mở
    ws = wb[sheet_htkt]

    if ws.max_row == 1:             # ktra
        new_id = 1
    else:
        last_id = ws.cell(row=ws.max_row, column=1).value
        new_id = int(last_id) + 1
    
    ws.append([                         # Ghi thêm 1 dòng
        new_id,
        data["USER"],
        data["KTDB"],
        data["TTVT"],
        data["LOAI"],
        data["NOI_DUNG"],
        data["KET_QUA"],
        data["GHI_CHU"],
        data["NGUOI_TAO"],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ])

    wb.save(excel)
    wb.close()
    
    

# =====================================================
# HTKT - Tab 2 - Tra cứu
# =====================================================

def load_htkt():

    df = pd.read_excel(excel, sheet_name=sheet_htkt)

    if not df.empty:
        df["NGÀY NHẬP"] = pd.to_datetime(df["NGÀY NHẬP"])

    return df

def search_htkt(tu_ngay, den_ngay, kieu, value):

    df = load_htkt()

    if df.empty:
        return df

    tu_ngay = pd.to_datetime(tu_ngay)
    den_ngay = pd.to_datetime(den_ngay) + pd.Timedelta(days=1)      # nếu thiếu pd.Timedelta(days=1) ==> sẽ trả về kết quả là 30/06/2026 00:00:00

    # Lọc ngày
    df = df[
        (df["NGÀY NHẬP"] >= tu_ngay) & (df["NGÀY NHẬP"] < den_ngay)
    ]

    # Lọc TTVT
    if kieu == "TTVT" and value != "TẤT CẢ":
        df = df[df["TTVT"] == value]

    # Lọc nhân sự
    if kieu == "NHAN_SU" and value != "TẤT CẢ":
        df = df[df["NHÂN SỰ"] == value]

    return df



# =====================================================
# HTKT - Tab 3 - Thống kế
# =====================================================
def thong_ke_thang(thang, nam):

    df = load_htkt()

    if df.empty:
        return df

    df = df[
        (df["NGÀY NHẬP"].dt.month == thang) &
        (df["NGÀY NHẬP"].dt.year == nam)
    ]

    return df


