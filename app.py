import streamlit as st
from sqlalchemy import create_engine
import queries

st.set_page_config(layout="wide")
st.title("📊 SID Retail – Business Dashboard")

DB_PATH = "sid_retail.db"
engine = create_engine(f"sqlite:///{DB_PATH}")

menu = st.sidebar.radio(
    "Menu",
    ["Omzet Bersih", "Laba Kotor", "Margin per Barang"]
)

if menu == "Omzet Bersih":
    df = queries.omzet_bersih(engine)
    st.subheader("Omzet Bersih Harian")
    st.dataframe(df, use_container_width=True)

elif menu == "Laba Kotor":
    df = queries.laba_kotor(engine)
    st.subheader("Laba Kotor Harian")
    st.dataframe(df, use_container_width=True)

elif menu == "Margin per Barang":
    df = queries.margin_per_barang(engine)
    st.subheader("Margin per Barang (Prioritas Bahaya)")
    st.dataframe(df, use_container_width=True)
