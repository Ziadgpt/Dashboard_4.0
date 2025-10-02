import streamlit as st
from metrics import compute_kpis

def run(bt):
    st.title("📑 Overview")
    kpis = compute_kpis(bt)
    st.json(kpis)
