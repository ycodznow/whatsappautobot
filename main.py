import streamlit as st
import pandas as pd
import pywhatkit as kit
import pyautogui as pg
import time
import random
import os

# 1. SETUP & CONFIG
st.set_page_config(page_title="Employee Scedhule Bot", layout="wide")


def force_close_tab():
    """Hard-closes the browser tab to save RAM."""
    time.sleep(2)
    if os.name == 'nt':  # Windows
        pg.hotkey('ctrl', 'w')
    else:  # Mac
        pg.hotkey('command', 'w')
    time.sleep(1)


def clean_phone_number(phone_val):
    """Fixes formatting issues like '97155.0' -> '+97155'"""
    s = str(phone_val).strip()
    if s == 'nan' or s == '': return None
    # Remove decimal .0 if it exists (common in Excel)
    s = s.split('.')[0]
    # Add + if missing
    if not s.startswith('+'):
        s = '+' + s
    return s


st.title("🚀 Employee Schedule AutoBot")
st.markdown("**Status:** Ready to Process 'Employee Schedule' Column")

# 2. FILE UPLOAD
uploaded_file = st.file_uploader("Upload Schedule (Excel)", type=['xlsx'])

if uploaded_file:
    # Read the file
    df = pd.read_excel(uploaded_file)

    # --- INTELLIGENT COLUMN CLEANING ---
    # This fixes the double spaces you have (e.g., "Employee  Name" -> "Employee Name")
    df.columns = df.columns.str.replace(r'\s+', ' ', regex=True).str.strip()

    # Fill NaN values to avoid "nan" in messages
    df = df.fillna('')

    st.write("### 🔍 Data Preview (Normalized)")
    st.dataframe(df.head(3))

    # Check if critical columns exist after cleaning
    required_cols = ['Employee Name', 'Employee Contact', 'Project Name']
    missing = [c for c in required_cols if c not in df.columns]

    if missing:
        st.error(f"❌ Missing Columns: {missing}. Please check your Excel headers.")
    else:
        if st.button("🔴 EXECUTE DISPATCH"):
            progress = st.progress(0)
            status_box = st.empty()

            for i, row in df.iterrows():
                try:
                    # 3. GET DATA
                    name = str(row.get('Employee Name', 'Staff')).strip()

                    # Target 'Employee Contact' specifically
                    raw_phone = row.get('Employee Contact', '')
                    phone = clean_phone_number(raw_phone)

                    if not phone or len(phone) < 8:
                        st.warning(f"⚠️ Row {i + 1}: Invalid Phone for {name}. Skipping.")
                        continue

                    # 4. BUILD MESSAGE
                    # Using your specific column names
                    msg = (
                        f"Hi {name},\n\n"
                        f"📅 Date: {row.get('Allocated Date', 'Today')}\n"
                        f"📍 Project: {row.get('Project Name', 'N/A')}\n"
                        f"🏢 Loc: {row.get('Location/ Address', '')}\n"  # Note: Mapped to your slash format
                        f"📝 Task: {row.get('Notes', '')}\n"
                        f"⏰ Time: {row.get('From Time', '')} - {row.get('To Time', '')}\n"
                        f"⏳ Total Hours: {row.get('Total Hours', '')}\n\n"
                        "Please acknowledge receipt."
                    )

                    status_box.info(f"🚀 Sending to {name} ({phone})...")

                    # 5. SEND & CLOSE
                    # wait_time=20 is the safety buffer for slow loading
                    kit.sendwhatmsg_instantly(phone, msg, wait_time=20, tab_close=True)

                    # Safety Lock: Ensure 'Enter' is pressed and tab is closed
                    time.sleep(4)
                    pg.press('enter')
                    force_close_tab()

                    st.success(f"✅ Sent: {name}")

                    # 6. ANTI-BAN JITTER
                    if i < len(df) - 1:
                        # Random delay between 25s and 45s
                        wait = random.randint(25, 45)
                        status_box.warning(f"❄️ Cooling down for {wait}s...")
                        time.sleep(wait)

                except Exception as e:
                    st.error(f"❌ Error on Row {i + 1}: {e}")
                    continue

                progress.progress((i + 1) / len(df))

            st.balloons()
            st.success("🎉 All Schedules Dispatched!")