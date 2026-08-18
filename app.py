import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# إعداد قاعدة البيانات
def init_db():
    conn = sqlite3.connect("site_attendance.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS employees (id INTEGER PRIMARY KEY, name TEXT UNIQUE, role TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS attendance (id INTEGER PRIMARY KEY, emp_name TEXT, date TEXT, status TEXT, notes TEXT)")
    conn.commit()
    conn.close()

init_db()

# إعداد الصفحة
st.set_page_config(page_title="منظومة المتابعة", layout="centered")
st.title("📋 منظومة تقييم العاملين")

# القائمة الجانبية أو اختيار الموظف
conn = sqlite3.connect("site_attendance.db")
employees = pd.read_sql("SELECT name FROM employees", conn)
conn.close()

selected_name = st.selectbox("اختر اسم الموظف:", options=employees['name'] if not employees.empty else ["لا يوجد"])

if selected_name != "لا يوجد":
    # عرض البيانات
    conn = sqlite3.connect("site_attendance.db")
    df = pd.read_sql(f"SELECT date, status, notes FROM attendance WHERE emp_name = '{selected_name}'", conn)
    conn.close()
    
    # حسابات التقييم
    total = len(df)
    absents = len(df[df['status'] == 'غياب بدون عذر'])
    lates = len(df[df['status'] == 'تأخير'])
    score = max(0, 100 - (absents * 5) - (lates * 2))
    
    # عرض النتائج في مربعات (Cards)
    col1, col2 = st.columns(2)
    col1.metric("التقييم النهائي", f"{score}/100")
    col2.metric("أيام الحضور", len(df[df['status'] == 'حضور']))
    
    st.write("---")
    st.subheader("سجل الحضور")
    st.table(df)

# فورم إضافة حركة جديدة
with st.expander("➕ تسجيل حركة جديدة"):
    with st.form("new_entry"):
        date = st.date_input("التاريخ")
        status = st.selectbox("الحالة", ["حضور", "غياب بدون عذر", "تأخير", "إجازة"])
        notes = st.text_input("ملاحظات")
        submitted = st.form_submit_button("حفظ")
        if submitted:
            conn = sqlite3.connect("site_attendance.db")
            c = conn.cursor()
            c.execute("INSERT INTO attendance (emp_name, date, status, notes) VALUES (?, ?, ?, ?)", 
                      (selected_name, str(date), status, notes))
            conn.commit()
            conn.close()
            st.success("تم الحفظ!")
            st.rerun()
