import streamlit as st
from export import to_pdf_branded, to_excel

def run(bt, kpis):
    st.title("📤 Export Reports")
    if st.button("📄 Export PDF"):
        pdf = to_pdf_branded("Strategy Report", {"client_name":"Demo"}, kpis, {})
        st.download_button("Download PDF", pdf, "report.pdf")
    if st.button("📊 Export Excel"):
        excel = to_excel({"Backtest": bt})
        st.download_button("Download Excel", excel, "report.xlsx")
