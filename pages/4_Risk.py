import streamlit as st
from visualization import equity_curve, drawdown

def run(bt):
    st.title("📉 Risk Analysis")
    st.plotly_chart(equity_curve(bt), use_container_width=True, key="risk_eq")
    st.plotly_chart(drawdown(bt), use_container_width=True, key="risk_dd")
