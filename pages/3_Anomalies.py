import streamlit as st
from anomaly_detector import detect_anomalies

def run(bt):
    st.title("⚠ Anomalies")
    anomalies = detect_anomalies(bt)
    if anomalies.empty:
        st.write("✅ No anomalies found.")
    else:
        st.dataframe(anomalies)
