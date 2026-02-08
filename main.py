import streamlit as st
import pandas as pd
from urllib.parse import quote

st.set_page_config(page_title="WhatsApp Cloud Portal", layout="wide")

st.title("📲 WhatsApp Schedule Portal")
st.markdown("Upload Excel and click the links to send via your WhatsApp Web.")

uploaded_file = st.file_uploader("Upload Excel", type=['xlsx'])

if uploaded_file:
    df = pd.read_excel(uploaded_file)
    df.columns = df.columns.str.replace(r'\s+', ' ', regex=True).str.strip()
    df = df.fillna('')

    for i, row in df.iterrows():
        name = str(row.get('Employee Name', 'Staff'))
        phone = str(row.get('Employee Contact', '')).strip().replace(".0", "").replace("+", "")

        if phone:
            # Build the professional message
            msg = (
                f"Hi {name},\n\n"
                f"📅 Date: {row.get('Allocated Date', '')}\n"
                f"📍 Project: {row.get('Project Name', '')}\n"
                f"📝 Task: {row.get('Notes', '')}\n"
                f"⏰ Time: {row.get('From Time', '')} to {row.get('To Time', '')}"
            )

            # --- FIXED URL STRUCTURE ---
            # Changed the second '?' to '&' and ensured the web.whatsapp format is correct
            wa_link = f"https://web.whatsapp.com/send/?phone={phone}&text={quote(msg)}"

            # Display a nice button for the client
            col1, col2 = st.columns([1, 4])
            with col1:
                st.write(f"**{name}**")
            with col2:
                st.markdown(f"👉 [Click to Send Schedule]({wa_link})")
            st.divider()